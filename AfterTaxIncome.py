from typing import Tuple, Dict


def getTaxRatio(income: int):
    # 综合所得税率表（年度）
    # taxBrackets = [
    #     (36000, 0.03, 0),  # 不超过36000元，税率3%，速算扣除数0
    #     (144000, 0.1, 2520),  # 超过36000至144000元，税率10%，速算扣除数2520
    #     (300000, 0.2, 16920),  # 超过144000至300000元，税率20%，速算扣除数16920
    #     (420000, 0.25, 31920),  # 超过300000至420000元，税率25%，速算扣除数31920
    #     (660000, 0.3, 52920),  # 超过420000至660000元，税率30%，速算扣除数52920
    #     (960000, 0.35, 85920),  # 超过660000至960000元，税率35%，速算扣除数85920
    #     (float('inf'), 0.45, 181920)  # 超过960000元，税率45%，速算扣除数181920
    # ]
    if income <= 36000:
        return 0.03, 0
    elif income <= 144000:
        return 0.1, 2520
    elif income <= 300000:
        return 0.2, 16920
    elif income <= 420000:
        return 0.25, 31920
    elif income <= 660000:
        return 0.3, 52920
    elif income <= 960000:
        return 0.35, 85920
    else:
        return 0.45, 181920


def calculateAfterTaxSalary(
    beforeTaxSalary: int,
    socialSecurityBase: int,
    socialSecurityRange: Tuple[int, int],
    providentFundBase: int,
    providentFundRange: Tuple[int, int],
    pfPersonalRatio: float,
    pfCompanyRatio: float,
    specialDeductions: Dict[str, int],
    bonusMonth: int,
    withMonthlyDetail: bool
):
    """
    计算员工每月税后工资及年终奖税后金额（支持单独计税/合并计税）

    参数
    ----------
    beforeTaxSalary : float
        当月税前工资，单位：元
    social_security_base : float
        社保基数，单位：元/月
    socialSecurityRange : tuple of (float, float)
        社保基数范围，元/月，元组形式 (min, max)，分别为社保基数下限和上限
    providentFundBase : float
        公积金基数，单位：元/月
    providentFundRange : tuple of (float, float)
        公积金基数范围，元/月，元组形式 (min, max)，分别为公积金基数下限和上限
    pfPersonalRatio : float
        公积金个人缴费比例，以小数形式表示（如0.08表示8%）
    pfCompanyRatio : float
        公积金公司缴费比例，以小数形式表示（如0.12表示12%）
    specialDeductions : dict
        7项专项附加扣除，字典形式，包含以下键值对（单位：元/月）：
        - 子女教育: float
        - 继续教育: float
        - 大病医疗: float
        - 住房贷款利息: float
        - 住房租金: float
        - 赡养老人: float
        - 3岁以下婴幼儿照护: float
    bonusMonth : int/float
        年终奖月数（如2表示年终奖为2个月的税前工资）
    withMonthlyDetail : bool, optional
        是否打印每月工资明细，默认值为False
    """

    # 每月免征额（起征点）
    exemption = 5000

    # 1. 社保个人缴费比例（全国大部分地区的常见比例，可根据当地调整）
    socialSecurityRatios = {
        'pension': 0.08,  # 养老保险8%
        'medical': 0.02,  # 医疗保险2%
        'unemployment': 0.005  # 失业保险0.5%
    }
    # 2025年杭州社保基数上下限（示例，可替换为当地数值）
    # 社保基数限制在上下限之间
    actualSocialSecurityBase = max(socialSecurityRange[0], min(socialSecurityBase, socialSecurityRange[1]))
    # 计算社保个人缴纳金额
    pensionFee = round(actualSocialSecurityBase * socialSecurityRatios['pension'])
    medicalFee = round(actualSocialSecurityBase * socialSecurityRatios['medical'])
    unemploymentFee = round(actualSocialSecurityBase * socialSecurityRatios['unemployment'])
    socialSecurityFee = pensionFee + medicalFee + unemploymentFee

    # 2. 公积金计算（个人部分，比例限制在5%-12%）
    pfBase = max(providentFundRange[0], min(providentFundBase, providentFundRange[1]))  # 限制比例范围
    pfPersonalFee = round(pfBase * pfPersonalRatio)
    # 公积金公司部分（税后一般不算，但是确实算到手）
    pfCompanyFee = round(pfBase * pfCompanyRatio)

    # 3. 专项附加扣除合计（7项）
    totalSpecialDeduction = sum(specialDeductions.values())

    # 4. 累计预扣法计算个税
    # 当月应纳税所得额（累计）
    monthlyTaxableIncome = beforeTaxSalary - exemption - socialSecurityFee - pfPersonalFee - totalSpecialDeduction

    totalTax = 0
    totalTaxableIncome = 0
    totalAfterSalary = 0
    print(f'税前{beforeTaxSalary}K, 社保基数{socialSecurityBase}, 公积金基数{providentFundBase}, 公积金比例{round(pfPersonalRatio*100)}%+{round(pfCompanyRatio*100)}%')
    for month in range(1, 13):
        totalTaxableIncome += monthlyTaxableIncome
        tax = monthlyTaxableIncome * getTaxRatio(totalTaxableIncome)[0]
        # print(getTaxRatio(totalTaxableIncome), pfPersonalFee, pfCompanyFee, tax)
        totalTax += tax
        afterTaxSalary = beforeTaxSalary - socialSecurityFee - pfPersonalFee - tax
        totalAfterSalary += round(afterTaxSalary)
        if withMonthlyDetail:
            print(f'{month}月税后现金{afterTaxSalary}, 另有公积金{pfPersonalFee + pfCompanyFee}, 还有社保{pensionFee + medicalFee}, 都算上{afterTaxSalary + pfPersonalFee + pfCompanyFee + pensionFee + medicalFee}')
    bonus = 0
    if bonusMonth > 0:
        totalBonusBeforeTax = beforeTaxSalary * bonusMonth
        bonus = round(max(bonus, round(totalBonusBeforeTax * (1 - getTaxRatio(totalBonusBeforeTax)[0]) + round(getTaxRatio(totalBonusBeforeTax)[1] / 12))))
    print(f'全年税后工资现金{totalAfterSalary}, 公积金{(pfPersonalFee + pfCompanyFee) * 12}, 社保{(pensionFee + medicalFee) * 12}, 年终{bonus}, 含年终社保公积金{totalAfterSalary + bonus + (pfPersonalFee + pfCompanyFee + pensionFee + medicalFee) * 12}')


if __name__ == '__main__':
    # 示例参数：税前工资20000，社保基数20000，公积金基数20000，公积金个人8%、公司12%，以及每项专项扣除
    specialDeductions = {
        '子女教育': 0,
        '继续教育': 0,
        '大病医疗': 0,
        '住房贷款利息': 0,
        '住房租金': 1500,
        '赡养老人': 3000,
        '3岁以下婴幼儿照护': 0
    }
    # 税前工资
    salary = 25000
    calculateAfterTaxSalary(
        beforeTaxSalary=salary,
        # 社保基数
        socialSecurityBase=salary,
        # 当地社保基数的范围
        socialSecurityRange=(4986, 25299),
        # 公积金基数
        providentFundBase=salary,
        # 当地公积金基数的范围
        providentFundRange=(2490, 40694),
        # 公积金个人缴纳比例
        pfPersonalRatio=0.12,
        # 公积金公司缴纳比例
        pfCompanyRatio=0.12,
        # 专项扣除，需在上面配好
        specialDeductions=specialDeductions,
        # 年终月数
        bonusMonth=1,
        withMonthlyDetail=True
    )
    