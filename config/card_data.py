# 机会卡和命运卡的数据配置
# is_good: True表示好事件，False表示坏事件

# 机会卡 - 全部是好事件
CHANCE_CARDS = [
    {
        "id": 1,
        "name": "股市大涨",
        "description": "你的股票投资获得丰厚回报！",
        "effect": "add_money",
        "value": 5000,
        "is_good": True,
    },
    {
        "id": 2,
        "name": "创业成功",
        "description": "你的初创公司获得天使投资！",
        "effect": "add_money",
        "value": 3000,
        "is_good": True,
    },
    {
        "id": 3,
        "name": "彩票中奖",
        "description": "你买的彩票中了二等奖！",
        "effect": "add_money",
        "value": 2000,
        "is_good": True,
    },
    {
        "id": 4,
        "name": "工作加薪",
        "description": "老板给你涨工资了！",
        "effect": "add_money",
        "value": 1500,
        "is_good": True,
    },
    {
        "id": 5,
        "name": "遗产继承",
        "description": "远方亲戚给你留下了一笔遗产！",
        "effect": "add_money",
        "value": 4000,
        "is_good": True,
    },
    {
        "id": 6,
        "name": "银行利息",
        "description": "银行给你结算存款利息！",
        "effect": "add_money",
        "value": 1000,
        "is_good": True,
    },
    {
        "id": 7,
        "name": "政府补贴",
        "description": "你获得了政府创业补贴！",
        "effect": "add_money",
        "value": 2500,
        "is_good": True,
    },
    {
        "id": 8,
        "name": "拆迁补偿",
        "description": "你的老房子拆迁获得补偿！",
        "effect": "add_money",
        "value": 3500,
        "is_good": True,
    },
    {
        "id": 9,
        "name": "瞬移到北京",
        "description": "有专车接你去北京！",
        "effect": "teleport",
        "value": 39,  # 北京的位置
        "is_good": True,
    },
    {
        "id": 10,
        "name": "瞬移到上海",
        "description": "头等舱机票已为你准备好！",
        "effect": "teleport",
        "value": 37,  # 重庆的位置（上海在数据中没有，用重庆代替）
        "is_good": True,
    },
    {
        "id": 11,
        "name": "前进3格",
        "description": "幸运女神眷顾你，前进3格！",
        "effect": "move_forward",
        "value": 3,
        "is_good": True,
    },
    {
        "id": 12,
        "name": "前进5格",
        "description": "有人开车送你一程！",
        "effect": "move_forward",
        "value": 5,
        "is_good": True,
    },
    {
        "id": 13,
        "name": "银行错误",
        "description": "银行多给你打了钱，不用还了！",
        "effect": "add_money",
        "value": 2000,
        "is_good": True,
    },
    {
        "id": 14,
        "name": "生日红包",
        "description": "今天你生日，所有玩家给你发红包！",
        "effect": "collect_from_all",
        "value": 500,
        "is_good": True,
    },
    {
        "id": 15,
        "name": "免费出狱",
        "description": "获得一张免罪卡，可出狱使用！",
        "effect": "get_out_of_jail_free",
        "value": 1,
        "is_good": True,
    },
    {
        "id": 16,
        "name": "退税",
        "description": "税务局退税给你！",
        "effect": "add_money",
        "value": 1500,
        "is_good": True,
    },
]

# 命运卡 - 混合正/负向事件（默认更多负向，节日期间正向概率增加）
FATE_CARDS = [
    # 负向事件（10张）
    {
        "id": 1,
        "name": "股市投资亏损",
        "description": "你的股票投资出现亏损！",
        "effect": "lose_money",
        "value": 2000,
        "is_good": False,
    },
    {
        "id": 2,
        "name": "医疗费用",
        "description": "你需要支付高额医疗费用！",
        "effect": "lose_money",
        "value": 2000,
        "is_good": False,
    },
    {
        "id": 3,
        "name": "交通事故",
        "description": "你开车撞了人，需要赔偿！",
        "effect": "lose_money",
        "value": 2500,
        "is_good": False,
    },
    {
        "id": 4,
        "name": "税务稽查",
        "description": "税务局查出你漏税，需要补交！",
        "effect": "lose_money",
        "value": 3500,
        "is_good": False,
    },
    {
        "id": 5,
        "name": "投资失败",
        "description": "你的投资项目失败了！",
        "effect": "lose_money",
        "value": 4000,
        "is_good": False,
    },
    {
        "id": 6,
        "name": "装修费用",
        "description": "你的房子需要翻修！",
        "effect": "lose_money",
        "value": 1500,
        "is_good": False,
    },
    {
        "id": 7,
        "name": "盗窃损失",
        "description": "你家被盗，丢失了贵重物品！",
        "effect": "lose_money",
        "value": 2000,
        "is_good": False,
    },
    {
        "id": 8,
        "name": "被警察抓捕",
        "description": "你被怀疑参与非法活动，被捕入狱！",
        "effect": "go_to_jail",
        "value": 9,  # 监狱位置
        "is_good": False,
    },
    {
        "id": 9,
        "name": "后退2格",
        "description": "你走错路了，需要后退！",
        "effect": "move_back",
        "value": 2,
        "is_good": False,
    },
    {
        "id": 10,
        "name": "后退3格",
        "description": "时间倒流，你回到了过去！",
        "effect": "move_back",
        "value": 3,
        "is_good": False,
    },
    # 正向事件（6张）
    {
        "id": 11,
        "name": "意外之财",
        "description": "你发现了一个埋藏的宝藏！",
        "effect": "add_money",
        "value": 3000,
        "is_good": True,
    },
    {
        "id": 12,
        "name": "银行错误",
        "description": "银行多给你打了钱，不用还了！",
        "effect": "add_money",
        "value": 2000,
        "is_good": True,
    },
    {
        "id": 13,
        "name": "彩票中奖",
        "description": "你买的彩票中了三等奖！",
        "effect": "add_money",
        "value": 1500,
        "is_good": True,
    },
    {
        "id": 14,
        "name": "朋友还钱",
        "description": "一个很久没联系的朋友突然还钱给你！",
        "effect": "add_money",
        "value": 1000,
        "is_good": True,
    },
    {
        "id": 15,
        "name": "政府补贴",
        "description": "你获得了政府创业补贴！",
        "effect": "add_money",
        "value": 2500,
        "is_good": True,
    },
    {
        "id": 16,
        "name": "生日红包",
        "description": "今天你生日，所有玩家给你发红包！",
        "effect": "collect_from_all",
        "value": 500,
        "is_good": True,
    },
]

# 随机事件（特殊格子使用）
RANDOM_EVENTS = [
    {
        "name": "天降横财",
        "description": "你在路上捡到一个钱包！",
        "effect": "add_money",
        "value": 2000,
    },
    {
        "name": "飞来横祸",
        "description": "一个花盆从楼上掉下来砸到你！",
        "effect": "lose_money",
        "value": 1500,
    },
    {
        "name": "偶遇贵人",
        "description": "你遇到一位贵人，给了你一笔资金！",
        "effect": "add_money",
        "value": 3000,
    },
    {
        "name": "卷入纠纷",
        "description": "你不小心卷入一场法律纠纷！",
        "effect": "lose_money",
        "value": 2500,
    },
    {
        "name": "中了小奖",
        "description": "你买饮料中了再来一瓶，兑换成现金！",
        "effect": "add_money",
        "value": 500,
    },
    {
        "name": "停车罚款",
        "description": "你的车停错了位置，被贴了罚单！",
        "effect": "lose_money",
        "value": 800,
    },
    {
        "name": "朋友还钱",
        "description": "一个很久没联系的朋友突然还钱给你！",
        "effect": "add_money",
        "value": 1500,
    },
    {
        "name": "手机摔坏",
        "description": "你的手机不小心摔坏了，需要修理！",
        "effect": "lose_money",
        "value": 2000,
    },
    {
        "name": "抽奖中奖",
        "description": "你参加商场抽奖活动中奖了！",
        "effect": "add_money",
        "value": 1800,
    },
    {
        "name": "慈善捐赠",
        "description": "你出于爱心进行了一笔慈善捐赠！",
        "effect": "lose_money",
        "value": 1000,
    },
]

# 卡牌效果类型说明
CARD_EFFECT_TYPES = {
    "add_money": "增加资金",
    "lose_money": "减少资金",
    "teleport": "传送到指定位置",
    "move_forward": "前进指定格数",
    "move_back": "后退指定格数",
    "go_to_jail": "进入监狱",
    "collect_from_all": "向所有玩家收取",
    "pay_to_all": "向所有玩家支付",
    "property_repair": "房产维修费用",
    "get_out_of_jail_free": "获得免罪卡",
}

# 验证卡牌数据
def validate_card_data():
    """验证卡牌数据是否正确"""
    assert len(CHANCE_CARDS) == 16, f"机会卡应该有16张，当前有{len(CHANCE_CARDS)}张"
    assert len(FATE_CARDS) == 16, f"命运卡应该有16张，当前有{len(FATE_CARDS)}张"
    assert len(RANDOM_EVENTS) == 10, f"随机事件应该有10个，当前有{len(RANDOM_EVENTS)}个"
    
    # 检查id是否唯一
    chance_ids = set()
    for card in CHANCE_CARDS:
        assert card["id"] not in chance_ids, f"机会卡id重复: {card['id']}"
        chance_ids.add(card["id"])
    
    fate_ids = set()
    for card in FATE_CARDS:
        assert card["id"] not in fate_ids, f"命运卡id重复: {card['id']}"
        fate_ids.add(card["id"])
    
    print("卡牌数据验证通过！")

if __name__ == "__main__":
    validate_card_data()
