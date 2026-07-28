HEAVENLY_STEMS = '甲乙丙丁戊己庚辛壬癸'
EARTHLY_BRANCHES = '子丑寅卯辰巳午未申酉戌亥'
ZODIAC = '鼠牛虎兔龍蛇馬羊猴雞狗豬'
AT_THE_SOUND = {
    '甲子': '海中金', '乙丑': '海中金', '丙寅': '爐中火', '丁卯': '爐中火',
    '戊辰': '大林木', '己巳': '大林木', '庚午': '路旁土', '辛未': '路旁土',
    '壬申': '劍鋒金', '癸酉': '劍鋒金', '甲戌': '山頭火', '乙亥': '山頭火',
    '丙子': '澗下水', '丁丑': '澗下水', '戊寅': '城頭土', '己卯': '城頭土',
    '庚辰': '白蠟金', '辛巳': '白蠟金', '壬午': '楊柳木', '癸未': '楊柳木',
    '甲申': '泉中水', '乙酉': '泉中水', '丙戌': '屋上土', '丁亥': '屋上土',
    '戊子': '霹靂火', '己丑': '霹靂火', '庚寅': '松柏木', '辛卯': '松柏木',
    '壬辰': '長流水', '癸巳': '長流水', '甲午': '砂石金', '乙未': '砂石金',
    '丙申': '山下火', '丁酉': '山下火', '戊戌': '平地木', '己亥': '平地木',
    '庚子': '壁上土', '辛丑': '壁上土', '壬寅': '金薄金', '癸卯': '金薄金',
    '甲辰': '覆燈火', '乙巳': '覆燈火', '丙午': '天河水', '丁未': '天河水',
    '戊申': '大驛土', '己酉': '大驛土', '庚戌': '釵環金', '辛亥': '釵環金',
    '壬子': '桑柘木', '癸丑': '桑柘木', '甲寅': '大溪水', '乙卯': '大溪水',
    '丙辰': '沙中土', '丁巳': '沙中土', '戊午': '天上火', '己未': '天上火',
    '庚申': '石榴木', '辛酉': '石榴木', '壬戌': '大海水', '癸亥': '大海水',
}
PING_YEAR = 1984  # 甲子鼠年

def gz_year(year):
    apart = year - PING_YEAR
    hs = HEAVENLY_STEMS[(apart % 10)]
    eb = EARTHLY_BRANCHES[(apart % 12)]
    return hs + eb

def zodiac(year):
    apart = year - PING_YEAR
    return ZODIAC[(apart % 12)]

def lotto_five_elements(year):
    result = {'金': [], '木': [], '水': [], '火': [], '土': []}
    for i in range(49):
        nian = year - i
        gz = gz_year(nian)
        sound = AT_THE_SOUND[gz]
        elem = sound[-1]
        if elem in result:
            result[elem].append(f"{i+1:02d}")
    return result

def print_five_elements_list(year):
    gz = gz_year(year)
    animal = zodiac(year)
    print(f"\n【{year}年_{gz}{animal}年 六合彩特碼_五行號碼對照表】\n")
    result = lotto_five_elements(year)
    for elem in ['金','木','水','火','土']:
        print(f"{elem}：{', '.join(result[elem])}")

if __name__ == '__main__':
    try:
        year = int(input("請輸入西元年份（如 2025）：").strip())
        print_five_elements_list(year)
    except Exception as e:
        print("輸入有誤，請輸入正確西元年數字！")