from config.constants import (
    ItemType,
    SpaceItemType,
    SPACE_UNIVERSE_EVENTS,
    SPACE_BLACK_HOLE_EVENTS
)


SPACE_CHANCE_CARDS = [
    {
        "id": 1,
        "name": "星际彩票中奖",
        "description": "你购买的星际彩票中了大奖！",
        "effect": "add_money",
        "value": 5000,
        "is_good": True,
    },
    {
        "id": 2,
        "name": "外星贸易订单",
        "description": "你收到了一笔外星贸易订单！",
        "effect": "add_money",
        "value": 4000,
        "is_good": True,
    },
    {
        "id": 3,
        "name": "太空矿石发现",
        "description": "你在小行星带发现了珍贵矿石！",
        "effect": "add_money",
        "value": 3500,
        "is_good": True,
    },
    {
        "id": 4,
        "name": "空间站分红",
        "description": "你投资的空间站获得了丰厚分红！",
        "effect": "add_money",
        "value": 3000,
        "is_good": True,
    },
    {
        "id": 5,
        "name": "银河联邦补贴",
        "description": "银河联邦发放了星球开发补贴！",
        "effect": "add_money",
        "value": 2500,
        "is_good": True,
    },
    {
        "id": 6,
        "name": "免费通行券",
        "description": "获得一张单次免过路费通行券！",
        "effect": "add_item",
        "value": ItemType.SHIELD,
        "is_good": True,
    },
    {
        "id": 7,
        "name": "空间瞬移卡",
        "description": "发现一张珍贵的空间瞬移卡！",
        "effect": "add_item",
        "value": SpaceItemType.SPACE_TELEPORT,
        "is_good": True,
    },
    {
        "id": 8,
        "name": "星尘护盾卡",
        "description": "获得一张星尘护盾卡！",
        "effect": "add_item",
        "value": SpaceItemType.STARDUST_SHIELD,
        "is_good": True,
    },
    {
        "id": 9,
        "name": "超空间跳跃",
        "description": "获得一次超空间跳跃，前进5格！",
        "effect": "move_forward",
        "value": 5,
        "is_good": True,
    },
    {
        "id": 10,
        "name": "虫洞传送",
        "description": "通过虫洞传送到随机位置！",
        "effect": "random_teleport",
        "value": 0,
        "is_good": True,
    },
    {
        "id": 11,
        "name": "引力助推",
        "description": "利用行星引力助推，前进3格！",
        "effect": "move_forward",
        "value": 3,
        "is_good": True,
    },
    {
        "id": 12,
        "name": "免税通行证",
        "description": "获得一张免税通行证！",
        "effect": "add_item",
        "value": ItemType.SHIELD,
        "is_good": True,
    },
    {
        "id": 13,
        "name": "星际商人馈赠",
        "description": "一位友善的星际商人赠送给你金币！",
        "effect": "add_money",
        "value": 2000,
        "is_good": True,
    },
    {
        "id": 14,
        "name": "银河银行利息",
        "description": "银河银行结算了你的存款利息！",
        "effect": "add_money",
        "value": 1500,
        "is_good": True,
    },
    {
        "id": 15,
        "name": "免罪卡",
        "description": "获得一张星际免罪卡！",
        "effect": "add_item",
        "value": ItemType.GET_OUT_OF_JAIL,
        "is_good": True,
    },
    {
        "id": 16,
        "name": "宇宙能量波动",
        "description": "宇宙能量波动让你获得意外之财！",
        "effect": "add_money",
        "value": 1800,
        "is_good": True,
    },
]


SPACE_FATE_CARDS = [
    {
        "id": 1,
        "name": "陨石灾害",
        "description": "陨石撞击了你的飞船，需要维修！",
        "effect": "lose_money",
        "value": 3000,
        "is_good": False,
    },
    {
        "id": 2,
        "name": "太空海盗袭击",
        "description": "你遭到了太空海盗的袭击！",
        "effect": "lose_money",
        "value": 2500,
        "is_good": False,
    },
    {
        "id": 3,
        "name": "超空间引擎故障",
        "description": "你的超空间引擎出现故障，需要维修！",
        "effect": "lose_money",
        "value": 2000,
        "is_good": False,
    },
    {
        "id": 4,
        "name": "星际征税",
        "description": "银河联邦税务局查税，需要补交税款！",
        "effect": "lose_money",
        "value": 3500,
        "is_good": False,
    },
    {
        "id": 5,
        "name": "引力异常",
        "description": "遭遇引力异常，飞船受损！",
        "effect": "lose_money",
        "value": 1500,
        "is_good": False,
    },
    {
        "id": 6,
        "name": "太空辐射",
        "description": "遭遇太空辐射，需要治疗！",
        "effect": "lose_money",
        "value": 1800,
        "is_good": False,
    },
    {
        "id": 7,
        "name": "小行星碰撞",
        "description": "飞船与小行星发生碰撞！",
        "effect": "lose_money",
        "value": 2200,
        "is_good": False,
    },
    {
        "id": 8,
        "name": "进入引力牢笼",
        "description": "你被吸入了星际引力牢笼！",
        "effect": "go_to_jail",
        "value": 0,
        "is_good": False,
    },
    {
        "id": 9,
        "name": "空间跳跃失误",
        "description": "空间跳跃坐标计算错误，后退3格！",
        "effect": "move_back",
        "value": 3,
        "is_good": False,
    },
    {
        "id": 10,
        "name": "虫洞不稳定",
        "description": "穿越虫洞时遭遇不稳定，后退2格！",
        "effect": "move_back",
        "value": 2,
        "is_good": False,
    },
    {
        "id": 11,
        "name": "星际补贴",
        "description": "银河联邦发放了紧急经济补贴！",
        "effect": "add_money",
        "value": 3000,
        "is_good": True,
    },
    {
        "id": 12,
        "name": "外星馈赠",
        "description": "友好的外星种族赠送给你礼物！",
        "effect": "add_money",
        "value": 2500,
        "is_good": True,
    },
    {
        "id": 13,
        "name": "发现废弃飞船",
        "description": "你发现了一艘废弃的飞船，里面有金币！",
        "effect": "add_money",
        "value": 2000,
        "is_good": True,
    },
    {
        "id": 14,
        "name": "空间跳跃成功",
        "description": "成功通过虫洞跳跃，前进4格！",
        "effect": "move_forward",
        "value": 4,
        "is_good": True,
    },
    {
        "id": 15,
        "name": "星际商人交易",
        "description": "与星际商人达成了一笔好交易！",
        "effect": "add_money",
        "value": 1500,
        "is_good": True,
    },
    {
        "id": 16,
        "name": "银河联邦奖励",
        "description": "银河联邦奖励你的星球开发贡献！",
        "effect": "add_money",
        "value": 3500,
        "is_good": True,
    },
]


SPACE_RANDOM_EVENTS = [
    {
        "name": "太空补给站奖励",
        "description": "你在太空补给站获得了额外奖励！",
        "effect": "add_money",
        "value": 2000,
    },
    {
        "name": "小行星带风险",
        "description": "穿越小行星带时遭遇风险！",
        "effect": "lose_money",
        "value": 1500,
    },
    {
        "name": "外星文明接触",
        "description": "你与友好的外星文明建立了联系！",
        "effect": "add_money",
        "value": 3000,
    },
    {
        "name": "超空间风暴",
        "description": "遭遇超空间风暴，飞船受损！",
        "effect": "lose_money",
        "value": 2000,
    },
    {
        "name": "星际黑市交易",
        "description": "你在星际黑市上做了一笔交易！",
        "effect": "add_money",
        "value": 1800,
    },
    {
        "name": "银河警察盘查",
        "description": "被银河警察盘查，支付了罚款！",
        "effect": "lose_money",
        "value": 1000,
    },
    {
        "name": "发现太空漂流物",
        "description": "你发现了有价值的太空漂流物！",
        "effect": "add_money",
        "value": 2500,
    },
    {
        "name": "空间站维修费用",
        "description": "你需要支付空间站停靠维修费用！",
        "effect": "lose_money",
        "value": 1200,
    },
    {
        "name": "星际快递奖励",
        "description": "你成功完成了一次星际快递任务！",
        "effect": "add_money",
        "value": 1500,
    },
    {
        "name": "太空垃圾撞击",
        "description": "飞船被太空垃圾撞击！",
        "effect": "lose_money",
        "value": 1800,
    },
]


def validate_space_card_data():
    """验证星际地图卡牌数据"""
    assert len(SPACE_CHANCE_CARDS) == 16, f"星际机会卡应该有16张，当前有{len(SPACE_CHANCE_CARDS)}张"
    assert len(SPACE_FATE_CARDS) == 16, f"星际命运卡应该有16张，当前有{len(SPACE_FATE_CARDS)}张"
    assert len(SPACE_RANDOM_EVENTS) == 10, f"星际随机事件应该有10个，当前有{len(SPACE_RANDOM_EVENTS)}个"
    
    chance_ids = set()
    for card in SPACE_CHANCE_CARDS:
        assert card["id"] not in chance_ids, f"星际机会卡id重复: {card['id']}"
        chance_ids.add(card["id"])
    
    fate_ids = set()
    for card in SPACE_FATE_CARDS:
        assert card["id"] not in fate_ids, f"星际命运卡id重复: {card['id']}"
        fate_ids.add(card["id"])
    
    print("星际地图卡牌数据验证通过！")


if __name__ == "__main__":
    validate_space_card_data()
