def zodiac_map(year):
    zodiacs = ['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','雞','狗','豬']
    base_year = 2025
    base_zodiac = '蛇'
    base_zodiac_idx = zodiacs.index(base_zodiac)
    # 計算當年生肖（01號的生肖）在表格的 index
    diff = (year - base_year) % 12
    cur_year_zodiac_idx = (base_zodiac_idx + diff) % 12

    num_map = {z: [] for z in zodiacs}
    for n in range(1, 50):
        # 計算今年的 n 號是屬於哪個生肖？
        # 算法為：該號與01號間隔，向後循環補到index
        # ex: (cur_year_zodiac_idx - ((n-1)%12)) % 12
        idx = (cur_year_zodiac_idx - (n - 1) % 12) % 12
        num_map[zodiacs[idx]].append(f"{n:02}")

    print(f"\n【{year}年_六合彩生肖對照表】")
    for z in zodiacs:
        balls = "、".join(num_map[z])
        print(f"{z}：{balls}")

if __name__ == "__main__":
    print("==== 六合彩 正碼 生肖球號對照小工具 ====")
    while True:
        try:
            y = int(input("\n請輸入年份（例如 2025）："))
            zodiac_map(y)
            ans = input("\n要查詢其他年份嗎？(y/n)：").strip().lower()
            if ans not in ['y', 'yes', '1', '再查', '繼續']:
                break
        except ValueError:
            print("請輸入有效的年份數字！")