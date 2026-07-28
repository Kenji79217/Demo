import math
import random

# --- 測試資料與設定 (根據測試計畫 Section 5) ---

# RTP 運營匯率 (格式: 基準幣別:運營幣別 的單位比率)
# INR --> CNY: 12.18 : 1 (代表 1 CNY = 12.18 INR)
# USDT --> CNY: 0.14 : 1 (代表 1 CNY = 0.14 USDT)
# 因此，我們需要計算 1 運營幣別等於多少 CNY。
EXCHANGE_RATES = {
    "CNY": 1.0,
    # 1 INR = 1 / 12.18 CNY ≈ 0.0821 CNY
    "INR": 1 / 12.18,
    # 1 USDT = 1 / 0.14 CNY ≈ 7.1428 CNY
    "USDT": 1 / 0.14,
}

# 各幣別的顯示精度 (四捨五入位數)
CURRENCY_PRECISION = {
    "CNY": 2,
    "INR": 2,
    "USD": 2, # 假設 USD 為 2 位小數
    "USDT": 4, # 假設 USDT 為 4 位小數
}

class RTPVerifier:
    """
    RTP 控制計算與準確度驗證模擬工具。
    專注於跨幣別換算、RTP 派彩計算及結果回填的邏輯驗證。
    """
    def __init__(self, base_currency="CNY", rates=EXCHANGE_RATES, precision=CURRENCY_PRECISION):
        self.base_currency = base_currency
        self.rates = rates
        self.precision = precision
        print(f"RTP 驗證器啟動，基準幣別: {self.base_currency}")
        print("-" * 30)

    def _round_value(self, value, currency):
        """依據幣別精度進行四捨五入."""
        decimal_places = self.precision.get(currency, 2)
        # 使用 round() 進行標準四捨五入
        return round(value, decimal_places)

    def _get_rate(self, currency):
        """取得 1 運營幣別 兌換 多少基準幣別 (CNY) 的匯率."""
        if currency == self.base_currency:
            return 1.0
        rate = self.rates.get(currency)
        if rate is None:
            raise ValueError(f"缺少 {currency} 到 {self.base_currency} 的匯率資訊。")
        return rate

    def calculate_expected_payout(self, bet_amount_oc, currency, rtp_percent):
        """
        模擬單筆注單的 RTP 結算流程 (Test Case 7.3 & 8)。

        流程:
        1. 運營幣別投注額 -> 基準幣別 (CNY)
        2. 基準幣 RTP 派彩計算
        3. 基準幣派彩 -> 運營幣別回填
        4. 依據運營幣別精度四捨五入

        Args:
            bet_amount_oc (float): 運營幣別 (OC) 的投注額。
            currency (str): 運營幣別代碼 (e.g., 'INR', 'USDT')。
            rtp_percent (float): 設定的 RTP 百分比 (e.g., 95.0)。

        Returns:
            dict: 包含所有計算中間值和最終結果的字典。
        """
        rtp_ratio = rtp_percent / 100.0
        rate_oc_to_cny = self._get_rate(currency)

        # 1. 運營幣別投注額換算為 CNY (基準幣)
        # 該期有效投注額換 CNY = 外幣投注額 * (1 外幣 / X CNY)
        bet_amount_cny = bet_amount_oc * rate_oc_to_cny
        # 依照 CNY 精度四捨五入 (通常為 2 位)
        bet_amount_cny_rounded = self._round_value(bet_amount_cny, self.base_currency)

        # 2. 基準幣 RTP 派彩計算
        # 玩家取得 (CNY) = 有效投注額換 CNY * RTP%
        player_payout_cny = bet_amount_cny_rounded * rtp_ratio
        player_payout_cny_rounded = self._round_value(player_payout_cny, self.base_currency)

        # 3. 基準幣派彩換算回運營幣別 (回填)
        # 換算回運營幣別的匯率為: 1 CNY 兌換 X 運營幣 (即 1 / rate_oc_to_cny)
        rate_cny_to_oc = 1.0 / rate_oc_to_cny
        player_payout_oc = player_payout_cny_rounded * rate_cny_to_oc

        # 4. 依據運營幣別精度四捨五入 (最終結果)
        player_payout_oc_final = self._round_value(player_payout_oc, currency)

        # 計算運營商利潤 (CNY)
        operator_profit_cny = bet_amount_cny_rounded - player_payout_cny_rounded
        # 運營商取得 (CNY) = 總投注額 (CNY) - 玩家取得 (CNY)
        operator_profit_cny_rounded = self._round_value(operator_profit_cny, self.base_currency)


        # 驗算: 最終派彩佔初始投注的實際 RTP
        # 實際 RTP = (最終派彩 OC * 換 CNY 匯率) / 初始投注 OC 換 CNY
        actual_rtp_cny_base = (player_payout_oc_final * rate_oc_to_cny) / bet_amount_cny_rounded * 100
        actual_rtp_cny_base_rounded = self._round_value(actual_rtp_cny_base, self.base_currency)


        return {
            "currency": currency,
            "target_rtp": rtp_percent,
            "bet_oc": bet_amount_oc,
            "bet_cny": bet_amount_cny_rounded,
            "rate_oc_to_cny": rate_oc_to_cny,
            "rate_cny_to_oc": rate_cny_to_oc,
            "payout_cny": player_payout_cny_rounded,
            "payout_oc_final": player_payout_oc_final,
            "profit_cny": operator_profit_cny_rounded,
            "actual_rtp_percent": actual_rtp_cny_base_rounded # 用於驗證四捨五入導致的微小偏差
        }

    def simulate_long_term_accuracy(self, currency, target_rtp, bet_amount, num_bets=10000):
        """
        模擬長期注單的 RTP 準確度 (Test Case 7.2)。

        注意: 這裡使用簡化的隨機派彩來模擬 RTP 控制器的長期效果。
        實際 RTP 逼近需要遊戲引擎和控制器的介入，此處僅驗證其數學趨勢。

        Args:
            currency (str): 運營幣別。
            target_rtp (float): 目標 RTP 百分比。
            bet_amount (float): 單次投注金額。
            num_bets (int): 模擬的注單數量。
        """
        print(f"\n--- 長期 RTP 準確度模擬 ({num_bets} 注單) ---")
        print(f"目標幣別: {currency}, 目標 RTP: {target_rtp}%, 單次投注: {bet_amount} {currency}")

        total_bet_oc = 0.0
        total_payout_oc = 0.0

        for _ in range(num_bets):
            # 獲取單次計算結果
            result = self.calculate_expected_payout(bet_amount, currency, target_rtp)

            # 累積總投注額和總派彩額
            total_bet_oc += bet_amount
            # 由於我們沒有實際的遊戲輸贏，這裡假設派彩是隨機的，
            # 但長期來看平均派彩應趨近於 'result["payout_oc_final"]'
            # 為了測試長期效果，我們需要一個更複雜的模擬，
            # 但為了驗證 RTP '逼近性'，我們直接計算期望派彩的總和。

            # 簡化: 假設每次都成功達到控制器的目標派彩金額
            # 只有當 RTP 控制器被觸發時，才可能派發 'result["payout_oc_final"]'
            # 這裡我們模擬 *達到門檻* 後的長期平均情況
            total_payout_oc += result["payout_oc_final"]

        # 換算回基準幣進行最終的 RTP 驗證
        rate_oc_to_cny = self._get_rate(currency)
        total_bet_cny = total_bet_oc * rate_oc_to_cny
        total_payout_cny = total_payout_oc * rate_oc_to_cny

        # 計算實際 RTP
        if total_bet_cny == 0:
            actual_rtp = 0
        else:
            actual_rtp = (total_payout_cny / total_bet_cny) * 100

        # 四捨五入至 2 位小數
        actual_rtp_rounded = self._round_value(actual_rtp, self.base_currency)

        print(f"總投注額 ({currency}): {self._round_value(total_bet_oc, currency):,}")
        print(f"總派彩額 ({currency}): {self._round_value(total_payout_oc, currency):,}")
        print(f"總投注額 (CNY): {self._round_value(total_bet_cny, self.base_currency):,}")
        print(f"總派彩額 (CNY): {self._round_value(total_payout_cny, self.base_currency):,}")
        print(f"---")
        print(f"目標 RTP: {target_rtp:.2f}%")
        print(f"實際平均 RTP (CNY 基準): {actual_rtp_rounded:.2f}%")
        # 依據 Test Plan (7.2 CNY 直接下注): 實測 RTP ≈ 95% (Δ≤0.3%)
        tolerance = 0.3
        deviation = abs(actual_rtp_rounded - target_rtp)
        status = "通過" if deviation <= tolerance else "失敗"
        print(f"RTP 偏差: {deviation:.2f}% (容許誤差 ≤ {tolerance}%) -> {status}")

# --- 測試案例執行 (Test Case Execution) ---
if __name__ == "__main__":
    verifier = RTPVerifier()

    # --- 測試案例 1: INR 跨幣別換算 (Test Case 7.3 - INR 例) ---
    print("\n\n=== 測試案例 1: INR 跨幣別計算 (RTP=95.0%) ===")
    INR_BET_AMOUNT = 10.0
    INR_RTP = 95.0
    try:
        result_inr = verifier.calculate_expected_payout(INR_BET_AMOUNT, "INR", INR_RTP)

        print(f"  > 基準幣匯率 (1 INR): {result_inr['rate_oc_to_cny']:.4f} CNY")
        print(f"  > 10 INR 換算 CNY: {INR_BET_AMOUNT} x {result_inr['rate_oc_to_cny']:.4f} = {result_inr['bet_cny']:.2f} CNY")
        print(f"  > 預期派彩 (CNY): {result_inr['bet_cny']:.2f} x {INR_RTP/100} = {result_inr['payout_cny']:.2f} CNY")
        print(f"  > 回填 INR (最終派彩): {result_inr['payout_cny']:.2f} x {result_inr['rate_cny_to_oc']:.2f} = {result_inr['payout_oc_final']:.2f} INR")
        print(f"  > 運營商利潤 (CNY): {result_inr['profit_cny']:.2f} CNY")
        print(f"  > [驗證] 最終 RTP (%): {result_inr['actual_rtp_percent']:.2f}% (因四捨五入可能微偏)")

        # 根據您的 Test Plan 7.3:
        # 轉 CNY：10/12.18 ≈ 0.821 CNY
        # 玩家回收 (CNY)：0.821×0.95 ≈ 0.780 CNY
        # 回填 INR：0.780×12.18 ≈ 9.51 INR
        # 驗證: 計算結果與預期是否一致 (四捨五入一致性是關鍵)

    except ValueError as e:
        print(f"計算錯誤: {e}")

    # --- 測試案例 2: USDT 跨幣別換算 (Test Case 7.3 - USDT 例) ---
    print("\n\n=== 測試案例 2: USDT 跨幣別計算 (RTP=99.99%) ===")
    USDT_BET_AMOUNT = 100.0
    USDT_RTP = 99.99
    try:
        result_usdt = verifier.calculate_expected_payout(USDT_BET_AMOUNT, "USDT", USDT_RTP)

        print(f"  > 基準幣匯率 (1 USDT): {result_usdt['rate_oc_to_cny']:.4f} CNY")
        print(f"  > 100 USDT 換算 CNY: {result_usdt['bet_cny']:.2f} CNY")
        print(f"  > 預期派彩 (CNY): {result_usdt['payout_cny']:.4f} CNY")
        print(f"  > 回填 USDT (最終派彩): {result_usdt['payout_oc_final']:.4f} USDT")
        print(f"  > 運營商利潤 (CNY): {result_usdt['profit_cny']:.4f} CNY")
        print(f"  > [驗證] 最終 RTP (%): {result_usdt['actual_rtp_percent']:.4f}% (接近 99.99%)")
    except ValueError as e:
        print(f"計算錯誤: {e}")


    # --- 測試案例 3: 長期 RTP 準確度驗證 (Test Case 7.2 & 7.3 合併) ---
    # 驗證長期趨近性
    verifier.simulate_long_term_accuracy(
        currency="CNY",
        target_rtp=80.00,
        bet_amount=100.0,
        num_bets=10000 # 模擬 10k 注單
    )

    verifier.simulate_long_term_accuracy(
        currency="INR",
        target_rtp=95.00,
        bet_amount=10.0,
        num_bets=20000 # 模擬 20k 注單
    )
