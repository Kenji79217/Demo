#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import readline from 'readline';
import { fileURLToPath } from 'url';
import { execSync } from 'child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// 讀取環境配置
const environmentsPath = path.join(__dirname, 'info/environments.json');
const environmentsData = JSON.parse(fs.readFileSync(environmentsPath, 'utf8'));
const environments = environmentsData.environments;

// 讀取商戶 token 配置
const merchantsPath = path.join(__dirname, 'info/merchants.json');
const merchantsData = JSON.parse(fs.readFileSync(merchantsPath, 'utf8'));
const merchants = merchantsData.merchants;

// 讀取 info 資料夾
const testcasesDir = path.join(__dirname, 'info');
const files = fs.readdirSync(testcasesDir)
    .filter(file => file.endsWith('.json') && !['merchants.json', 'environments.json'].includes(file))
    .sort();

if (files.length === 0) {
    console.error('❌ 錯誤：info 資料夾內沒有測試用例');
    process.exit(1);
}

console.log('\n╔════════════════════════════════════════╗');
console.log('║     📊 大量投注 - 選擇環境         ║');
console.log('╚════════════════════════════════════════╝\n');

// 顯示環境選項
const environmentKeys = Object.keys(environments);
environmentKeys.forEach((key, index) => {
    const env = environments[key];
    console.log(`  ${index + 1}. ${env.name}`);
});

console.log();

// 建立 readline 介面
const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

rl.question(`請輸入數字選擇環境 (1-${environmentKeys.length}): `, (envAnswer) => {
    const envChoice = parseInt(envAnswer, 10);

    if (isNaN(envChoice) || envChoice < 1 || envChoice > environmentKeys.length) {
        console.error('❌ 無效的選擇');
        rl.close();
        process.exit(1);
    }

    const selectedEnvKey = environmentKeys[envChoice - 1];
    const selectedEnv = environments[selectedEnvKey];

    console.log(`\n✅ 已選擇環境: ${selectedEnv.name}\n`);

    console.log('╔════════════════════════════════════════╗');
    console.log('║     📊 大量投注 - 選擇商戶幣別     ║');
    console.log('╚════════════════════════════════════════╝\n');

    // 顯示幣別選項
    const merchantCodes = Object.keys(merchants);
    merchantCodes.forEach((code, index) => {
        const merchant = merchants[code];
        console.log(`  ${index + 1}. ${merchant.name} (${code})`);
    });

    console.log();

    rl.question(`請輸入數字選擇商戶 (1-${merchantCodes.length}): `, (merchantAnswer) => {
        const merchantChoice = parseInt(merchantAnswer, 10);

        if (isNaN(merchantChoice) || merchantChoice < 1 || merchantChoice > merchantCodes.length) {
            console.error('❌ 無效的選擇');
            rl.close();
            process.exit(1);
        }

        const selectedMerchantCode = merchantCodes[merchantChoice - 1];
        const selectedMerchant = merchants[selectedMerchantCode];

        console.log(`\n✅ 已選擇商戶: ${selectedMerchant.name}\n`);

        console.log('╔════════════════════════════════════════╗');
        console.log('║     📊 壓力測試選單 - 選擇投注腳本     ║');
        console.log('╚════════════════════════════════════════╝\n');

        // 顯示測試用例選項
        files.forEach((file, index) => {
            const testName = path.basename(file, '.json');
            console.log(`  ${index + 1}. ${testName}`);
        });

        console.log();

        rl.question(`請輸入數字選擇測試用例 (1-${files.length}): `, (testAnswer) => {
            const testChoice = parseInt(testAnswer, 10);

            if (isNaN(testChoice) || testChoice < 1 || testChoice > files.length) {
                console.error('❌ 無效的選擇');
                rl.close();
                process.exit(1);
            }

            const selectedFile = files[testChoice - 1];
            const testcaseName = path.basename(selectedFile, '.json');

            console.log(`\n✅ 已選擇測試用例: ${testcaseName}`);
            console.log('🚀 開始執行壓力測試...\n');

            rl.close();

            // 執行 K6 測試，傳入環境、商戶 token 和測試用例
            try {
                const command = `k6 run betting_stress_test.js --env BASE_URL="${selectedEnv.url}" --env MERCHANT_TOKEN="${selectedMerchant.token}" --env TESTCASE=${testcaseName} --env GAME_KEY=${testcaseName}`;
                console.log(`📍 環境: ${selectedEnv.name}`);
                console.log(`💰 商戶: ${selectedMerchant.name}`);
                console.log(`📝 測試用例: ${testcaseName}\n`);
                execSync(command, { stdio: 'inherit', cwd: __dirname });
            } catch (error) {
                console.error('\n❌ 測試執行失敗');
                process.exit(1);
            }
        });
    });
});
