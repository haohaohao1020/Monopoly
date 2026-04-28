from config.constants import PropertyType

# 棋盘地块配置 - 环形布局，共40个格子
# 按顺时针顺序：起点 -> 底部 -> 右下角 -> 右侧 -> 右上角 -> 顶部 -> 左上角 -> 左侧 -> 左下角

BOARD_DATA = [
    # ===== 起点 (位置0) =====
    {
        "id": 0,
        "name": "起点",
        "type": PropertyType.START,
        "description": "路过获得2000元，停留获得5000元",
    },
    
    # ===== 底部街道 (位置1-9) - 棕色街区 =====
    {
        "id": 1,
        "name": "拉萨",
        "type": PropertyType.PROPERTY,
        "district": "棕色",
        "district_color": (139, 69, 19),
        "price": 600,
        "base_rent": 20,
        "description": "西藏首府，高原明珠",
    },
    {
        "id": 2,
        "name": "命运卡",
        "type": PropertyType.FATE,
        "description": "抽取一张命运卡",
    },
    {
        "id": 3,
        "name": "西宁",
        "type": PropertyType.PROPERTY,
        "district": "棕色",
        "district_color": (139, 69, 19),
        "price": 600,
        "base_rent": 40,
        "description": "青海省会，夏都",
    },
    {
        "id": 4,
        "name": "个人所得税",
        "type": PropertyType.TAX,
        "tax_type": "income",
        "tax_amount": 1000,
        "description": "缴纳1000元个人所得税",
    },
    {
        "id": 5,
        "name": "乌鲁木齐",
        "type": PropertyType.PROPERTY,
        "district": "浅蓝色",
        "district_color": (173, 216, 230),
        "price": 1000,
        "base_rent": 60,
        "description": "新疆首府，亚心之都",
    },
    {
        "id": 6,
        "name": "机会卡",
        "type": PropertyType.CHANCE,
        "description": "抽取一张机会卡",
    },
    {
        "id": 7,
        "name": "呼和浩特",
        "type": PropertyType.PROPERTY,
        "district": "浅蓝色",
        "district_color": (173, 216, 230),
        "price": 1000,
        "base_rent": 60,
        "description": "内蒙古首府，青城",
    },
    {
        "id": 8,
        "name": "银川",
        "type": PropertyType.PROPERTY,
        "district": "浅蓝色",
        "district_color": (173, 216, 230),
        "price": 1200,
        "base_rent": 80,
        "description": "宁夏首府，凤凰城",
    },
    {
        "id": 9,
        "name": "监狱",
        "type": PropertyType.JAIL,
        "description": "只是路过监狱，安全",
    },
    
    # ===== 右侧街道 (位置10-19) - 紫色/橙色街区 =====
    {
        "id": 10,
        "name": "兰州",
        "type": PropertyType.PROPERTY,
        "district": "紫色",
        "district_color": (148, 0, 211),
        "price": 1400,
        "base_rent": 100,
        "description": "甘肃省会，金城",
    },
    {
        "id": 11,
        "name": "福利广场",
        "type": PropertyType.WELFARE,
        "description": "领取福利金",
    },
    {
        "id": 12,
        "name": "西安",
        "type": PropertyType.PROPERTY,
        "district": "紫色",
        "district_color": (148, 0, 211),
        "price": 1400,
        "base_rent": 100,
        "description": "陕西省会，十三朝古都",
    },
    {
        "id": 13,
        "name": "太原",
        "type": PropertyType.PROPERTY,
        "district": "紫色",
        "district_color": (148, 0, 211),
        "price": 1600,
        "base_rent": 120,
        "description": "山西省会，龙城",
    },
    {
        "id": 14,
        "name": "石家庄",
        "type": PropertyType.PROPERTY,
        "district": "橙色",
        "district_color": (255, 165, 0),
        "price": 1800,
        "base_rent": 140,
        "description": "河北省会，燕赵重镇",
    },
    {
        "id": 15,
        "name": "命运卡",
        "type": PropertyType.FATE,
        "description": "抽取一张命运卡",
    },
    {
        "id": 16,
        "name": "济南",
        "type": PropertyType.PROPERTY,
        "district": "橙色",
        "district_color": (255, 165, 0),
        "price": 1800,
        "base_rent": 140,
        "description": "山东省会，泉城",
    },
    {
        "id": 17,
        "name": "豪宅税",
        "type": PropertyType.TAX,
        "tax_type": "luxury",
        "tax_amount": 2000,
        "description": "缴纳2000元豪宅税",
    },
    {
        "id": 18,
        "name": "郑州",
        "type": PropertyType.PROPERTY,
        "district": "橙色",
        "district_color": (255, 165, 0),
        "price": 2000,
        "base_rent": 160,
        "description": "河南省会，商都",
    },
    {
        "id": 19,
        "name": "免费休息",
        "type": PropertyType.FREE_PARKING,
        "description": "免费休息区，无任何事件",
    },
    
    # ===== 顶部街道 (位置20-29) - 红色/黄色街区 =====
    {
        "id": 20,
        "name": "合肥",
        "type": PropertyType.PROPERTY,
        "district": "红色",
        "district_color": (220, 20, 60),
        "price": 2200,
        "base_rent": 180,
        "description": "安徽省会，庐州",
    },
    {
        "id": 21,
        "name": "随机事件",
        "type": PropertyType.RANDOM_EVENT,
        "description": "触发随机事件",
    },
    {
        "id": 22,
        "name": "南京",
        "type": PropertyType.PROPERTY,
        "district": "红色",
        "district_color": (220, 20, 60),
        "price": 2200,
        "base_rent": 180,
        "description": "江苏省会，六朝古都",
    },
    {
        "id": 23,
        "name": "机会卡",
        "type": PropertyType.CHANCE,
        "description": "抽取一张机会卡",
    },
    {
        "id": 24,
        "name": "杭州",
        "type": PropertyType.PROPERTY,
        "district": "红色",
        "district_color": (220, 20, 60),
        "price": 2400,
        "base_rent": 200,
        "description": "浙江省会，人间天堂",
    },
    {
        "id": 25,
        "name": "福州",
        "type": PropertyType.PROPERTY,
        "district": "黄色",
        "district_color": (255, 215, 0),
        "price": 2600,
        "base_rent": 220,
        "description": "福建省会，榕城",
    },
    {
        "id": 26,
        "name": "厦门",
        "type": PropertyType.PROPERTY,
        "district": "黄色",
        "district_color": (255, 215, 0),
        "price": 2600,
        "base_rent": 220,
        "description": "经济特区，鹭岛",
    },
    {
        "id": 27,
        "name": "资产税",
        "type": PropertyType.TAX,
        "tax_type": "asset",
        "tax_amount": 3000,
        "description": "缴纳3000元资产税",
    },
    {
        "id": 28,
        "name": "广州",
        "type": PropertyType.PROPERTY,
        "district": "黄色",
        "district_color": (255, 215, 0),
        "price": 2800,
        "base_rent": 240,
        "description": "广东省会，羊城",
    },
    {
        "id": 29,
        "name": "去监狱",
        "type": PropertyType.GO_TO_JAIL,
        "description": "直接被送往监狱",
    },
    
    # ===== 左侧街道 (位置30-39) - 绿色/深蓝色街区 =====
    {
        "id": 30,
        "name": "深圳",
        "type": PropertyType.PROPERTY,
        "district": "绿色",
        "district_color": (34, 139, 34),
        "price": 3000,
        "base_rent": 260,
        "description": "经济特区，鹏城",
    },
    {
        "id": 31,
        "name": "海口",
        "type": PropertyType.PROPERTY,
        "district": "绿色",
        "district_color": (34, 139, 34),
        "price": 3000,
        "base_rent": 260,
        "description": "海南省会，椰城",
    },
    {
        "id": 32,
        "name": "命运卡",
        "type": PropertyType.FATE,
        "description": "抽取一张命运卡",
    },
    {
        "id": 33,
        "name": "南宁",
        "type": PropertyType.PROPERTY,
        "district": "绿色",
        "district_color": (34, 139, 34),
        "price": 3200,
        "base_rent": 280,
        "description": "广西首府，绿城",
    },
    {
        "id": 34,
        "name": "昆明",
        "type": PropertyType.PROPERTY,
        "district": "深蓝色",
        "district_color": (0, 0, 139),
        "price": 3500,
        "base_rent": 350,
        "description": "云南省会，春城",
    },
    {
        "id": 35,
        "name": "贵阳",
        "type": PropertyType.PROPERTY,
        "district": "深蓝色",
        "district_color": (0, 0, 139),
        "price": 3500,
        "base_rent": 350,
        "description": "贵州省会，林城",
    },
    {
        "id": 36,
        "name": "机会卡",
        "type": PropertyType.CHANCE,
        "description": "抽取一张机会卡",
    },
    {
        "id": 37,
        "name": "重庆",
        "type": PropertyType.PROPERTY,
        "district": "深蓝色",
        "district_color": (0, 0, 139),
        "price": 4000,
        "base_rent": 500,
        "description": "直辖市，山城",
    },
    {
        "id": 38,
        "name": "天津",
        "type": PropertyType.PROPERTY,
        "district": "紫色",
        "district_color": (75, 0, 130),
        "price": 4000,
        "base_rent": 500,
        "description": "直辖市，津门",
    },
    {
        "id": 39,
        "name": "北京",
        "type": PropertyType.PROPERTY,
        "district": "紫色",
        "district_color": (75, 0, 130),
        "price": 4000,
        "base_rent": 500,
        "description": "首都，帝都",
    },
]

# 验证棋盘数据完整性
def validate_board_data():
    """验证棋盘数据是否正确"""
    assert len(BOARD_DATA) == 40, f"棋盘应该有40个格子，当前有{len(BOARD_DATA)}个"
    
    # 检查id是否连续
    for i in range(40):
        assert BOARD_DATA[i]["id"] == i, f"格子id不连续，位置{i}的id是{BOARD_DATA[i]['id']}"
    
    # 检查起点和特殊格子
    assert BOARD_DATA[0]["type"] == PropertyType.START, "位置0应该是起点"
    assert BOARD_DATA[9]["type"] == PropertyType.JAIL, "位置9应该是监狱"
    assert BOARD_DATA[19]["type"] == PropertyType.FREE_PARKING, "位置19应该是免费休息"
    assert BOARD_DATA[29]["type"] == PropertyType.GO_TO_JAIL, "位置29应该是去监狱"
    
    print("棋盘数据验证通过！")

# 获取街区所有地块
def get_district_properties(district_name):
    """获取指定街区的所有地块"""
    return [p for p in BOARD_DATA if p.get("district") == district_name]

# 获取所有街区名称
def get_all_districts():
    """获取所有街区名称"""
    districts = set()
    for p in BOARD_DATA:
        if p.get("district"):
            districts.add(p["district"])
    return sorted(list(districts))

# 验证数据
if __name__ == "__main__":
    validate_board_data()
    print("所有街区:", get_all_districts())
