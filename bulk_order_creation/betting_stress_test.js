import http from 'k6/http';
import { check, sleep } from 'k6';
import { SharedArray } from 'k6/data';

// --- 載入外部配置 ---
const CONFIG = JSON.parse(open('./config.json'));

const BASE_URL = __ENV.BASE_URL || CONFIG.BASE_URL;
const MERCHANT_TOKEN = __ENV.MERCHANT_TOKEN || CONFIG.MERCHANT_TOKEN;
const PLAYER_COUNT = CONFIG.PLAYER_COUNT;
const TESTCASE = __ENV.TESTCASE || 'game_config_6';
const GAME_KEY = __ENV.GAME_KEY || TESTCASE;
const PLAYER_PREFIX = 'test';
const STAKE = 10;

// 載入投注測試用例
const testCases = new SharedArray('testCases', function () {
    return JSON.parse(open(`./info/${TESTCASE}.json`));
});

export const options = {
    scenarios: {
        betting_load: {
            executor: 'constant-vus',
            vus: CONFIG.VUs,
            duration: CONFIG.DURATION,
        },
    },
    thresholds: {
        http_req_duration: ['p(95)<2000', 'p(99)<3000'], // 95% 的請求需在 2000ms 內, 99% 在 3000ms 內
        http_req_failed: ['rate<0.05'],   // 錯誤率需低於 5%
    },
    insecureSkipTLSVerify: true,
    setupTimeout: '600s', // 增加 setup 逾時時間到 600 秒
    teardownTimeout: '60s',
};

// --- 第一階段：Pre-warming (帳號預熱) ---
export function setup() {
    console.log(`🚀 開始併行預熱階段 (總數: ${PLAYER_COUNT})...`);
    let playerTokens = {};
    const BATCH_SIZE = 100; // 每次同時處理 100 個帳號

    for (let i = 1; i <= PLAYER_COUNT; i += BATCH_SIZE) {
        let loginBatch = {};
        for (let j = 0; j < BATCH_SIZE && (i + j) <= PLAYER_COUNT; j++) {
            const acc = `${PLAYER_PREFIX}${i + j}`;
            loginBatch[acc] = {
                method: 'POST',
                url: `${BASE_URL}/merchant/players/${acc}/login`,
                body: JSON.stringify({ deviceType: 0, gameKey: GAME_KEY, lang: 'en-US' }),
                params: { headers: { 'Content-Type': 'application/json', 'Authorization': MERCHANT_TOKEN } },
            };
        }

        // 1. 批量嘗試登入
        let resps = http.batch(loginBatch);
        let registerNeeded = {};

        for (let acc in resps) {
            if (resps[acc].status === 200) {
                playerTokens[acc] = resps[acc].json().data.token;
            } else if (resps[acc].status === 404) {
                registerNeeded[acc] = true;
            }
        }

        // 2. 如果有人需要註冊，執行批量註冊與上分
        if (Object.keys(registerNeeded).length > 0) {
            console.log(`👤 正在併行註冊 ${Object.keys(registerNeeded).length} 個新帳號...`);
            let regBatch = {};
            let fundBatch = {};

            for (let acc in registerNeeded) {
                regBatch[acc] = {
                    method: 'POST',
                    url: `${BASE_URL}/merchant/players/${acc}/register`,
                    body: JSON.stringify({ playerName: acc }),
                    params: { headers: { 'Content-Type': 'application/json', 'Authorization': MERCHANT_TOKEN } },
                };
                fundBatch[acc] = {
                    method: 'POST',
                    url: `${BASE_URL}/merchant/players/${acc}/wallet-transfer`,
                    body: JSON.stringify({ transactionID: `k6_pre_${Date.now()}_${acc}`, amount: 100000 }),
                    params: { headers: { 'Content-Type': 'application/json', 'Authorization': MERCHANT_TOKEN } },
                };
            }

            http.batch(regBatch); // 批量註冊
            http.batch(fundBatch); // 批量上分

            // 註冊完後再批量拿一次 Token
            let retryResps = http.batch(loginBatch);
            for (let acc in retryResps) {
                if (retryResps[acc].status === 200) {
                    playerTokens[acc] = retryResps[acc].json().data.token;
                }
            }
        }
        console.log(`已處理 ${Math.min(i + BATCH_SIZE - 1, PLAYER_COUNT)} / ${PLAYER_COUNT}...`);
    }

    const round = getCurrentRound(playerTokens[`${PLAYER_PREFIX}1`]);
    console.log(`✅ 預熱完成。當前期號: ${round}`);
    return { tokens: playerTokens, round: round };
}

let currentRound = null;

// --- 第二階段：Pure Betting (純投注壓測) ---
export default function (data) {
    // 每個 VU 分配一個帳號 (例如 VU 1 用 test1, VU 100 用 test100)
    const account = `${PLAYER_PREFIX}${__VU}`;
    const token = data.tokens[account];

    // 初始化或更新本地期號
    if (!currentRound) {
        currentRound = data.round;
    }

    if (!token) {
        console.error(`❌ VU ${__VU} 找不到對應帳號 ${account} 的 Token，請檢查 PLAYER_COUNT 設定`);
        sleep(1);
        return;
    }

    // 隨機選一個玩法進行投注
    const tc = testCases[Math.floor(Math.random() * testCases.length)];

    const payload = JSON.stringify({
        gameKey: GAME_KEY,
        round: currentRound, // 使用本地維護的期號
        lang: 'zh-CN',
        items: [{
            ruleID: tc.RuleID,
            options: tc.Options,
            stake: STAKE,
            odds: tc.Odds
        }]
    });

    const params = {
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`,
        },
    };

    let res = http.post(`${BASE_URL}/order`, payload, params);

    // --- 第一輪檢測與自動修復 ---
    let resData = getJson(res);
    let errCode = resData.code || '';

    // 1. 處理期號過期 (Market Closed)
    if (errCode === 'ORDER_MARKET_CLOSED') {
        console.warn(`🔄 期號過期 (${currentRound})，獲取新期號並重試...`);
        const newRound = getCurrentRound(token);
        if (newRound) {
            currentRound = newRound;
            const retryPayload = JSON.parse(payload);
            retryPayload.round = newRound;
            res = http.post(`${BASE_URL}/order`, JSON.stringify(retryPayload), params);
            resData = getJson(res);
            errCode = resData.code || '';
        }
    }

    // 2. 處理餘額不足 (Insufficient Balance)
    if (errCode === 'INSUFFICIENT_BALANCE') {
        console.warn(`💰 餘額不足 (${account})，自動充值 10000 並重試...`);
        if (rechargeAccount(account, 10000)) {
            sleep(0.5); // 等待同步
            res = http.post(`${BASE_URL}/order`, payload, params);
            resData = getJson(res);
            errCode = resData.code || '';
        }
    }

    // --- 最終結果檢查 (只記錄最終成敗) ---
    const isSuccess = res.status === 200 && errCode === 'SUCCESS';

    check(res, {
        '1. Final Success Rate': (r) => isSuccess,
        '2. No Unexpected System Error': (r) => isSuccess || errCode === 'ORDER_MARKET_CLOSED' || errCode === 'INSUFFICIENT_BALANCE',
    });

    if (!isSuccess) {
        console.error(`🚨 [下注失敗] 帳號: ${account}, 代碼: ${errCode}, 狀態: ${res.status}`);
    }

    // 模擬休息
    sleep(Math.random() * 2 + 1);
}

// --- 工具函數 ---
function getJson(res) {
    try {
        return res.json() || {};
    } catch (e) {
        return {};
    }
}
function rechargeAccount(account, amount) {
    const fundUrl = `${BASE_URL}/merchant/players/${account}/wallet-transfer`;
    const payload = JSON.stringify({
        transactionID: `k6_auto_${Date.now()}_${account}`,
        amount: amount
    });
    const params = { headers: { 'Content-Type': 'application/json', 'Authorization': MERCHANT_TOKEN } };
    const res = http.post(fundUrl, payload, params);

    if (res.status === 200 || res.status === 201) {
        return true;
    }
    console.error(`❌ 充值失敗: ${account}, 狀態: ${res.status}, 回傳: ${res.body}`);
    return false;
}

function loginOrRegister(account) {
    const loginUrl = `${BASE_URL}/merchant/players/${account}/login`;
    const payload = JSON.stringify({ deviceType: 0, gameKey: GAME_KEY, lang: 'en-US' });
    const params = { headers: { 'Content-Type': 'application/json', 'Authorization': MERCHANT_TOKEN } };
    let res = http.post(loginUrl, payload, params);

    // 如果 404，執行註冊與上分
    if (res.status === 404) {
        console.log(`👤 帳號 ${account} 不存在，執行自動註冊...`);
        const regUrl = `${BASE_URL}/merchant/players/${account}/register`;
        http.post(regUrl, JSON.stringify({ playerName: account }), params);

        // 自動上分 100,000
        rechargeAccount(account, 100000);

        // 註冊完重新登入
        res = http.post(loginUrl, payload, params);
    }
    if (res.status === 200) {
        return res.json().data.token;
    }
    return null;
}

function getCurrentRound(token) {
    const res = http.get(`${BASE_URL}/lottery/round?gameKey=${GAME_KEY}`, {
        headers: { 'Authorization': `Bearer ${token}` }
    });
    if (res.status === 200) {
        return res.json().data.roundInfo[0].round;
    }
    throw new Error('無法獲取期號，壓測中止');
}
