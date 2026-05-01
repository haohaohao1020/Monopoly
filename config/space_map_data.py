from config.constants import (
    PropertyType, 
    SpacePropertyType, 
    OrbitType, 
    PlanetGrade,
    SPACE_DISTRICT_COLORS,
    SPACE_MAP_CONFIG
)


SPACE_BOARD_DATA = []

_inner_count = SPACE_MAP_CONFIG["orbits"]["inner"]["count"]
_middle_count = SPACE_MAP_CONFIG["orbits"]["middle"]["count"]
_outer_count = SPACE_MAP_CONFIG["orbits"]["outer"]["count"]

_price_multipliers = {
    "inner": SPACE_MAP_CONFIG["orbits"]["inner"]["price_multiplier"],
    "middle": SPACE_MAP_CONFIG["orbits"]["middle"]["price_multiplier"],
    "outer": SPACE_MAP_CONFIG["orbits"]["outer"]["price_multiplier"],
}


def _create_property(prop_id: int, name: str, district: str, 
                     base_price: int, base_rent: int, orbit: str,
                     grade: str = PlanetGrade.COMMON) -> dict:
    """创建星球领地格子"""
    multiplier = _price_multipliers.get(orbit, 1.0)
    price = int(base_price * multiplier)
    rent = int(base_rent * multiplier)
    
    return {
        "id": prop_id,
        "name": name,
        "type": PropertyType.PROPERTY,
        "district": district,
        "district_color": SPACE_DISTRICT_COLORS.get(district, (128, 128, 128)),
        "orbit": orbit,
        "planet_grade": grade,
        "price": price,
        "base_rent": rent,
        "description": f"{grade}星球 - {district}",
    }


def _create_special(prop_id: int, name: str, prop_type: str, 
                    description: str, orbit: str, **kwargs) -> dict:
    """创建特殊格子"""
    result = {
        "id": prop_id,
        "name": name,
        "type": prop_type,
        "orbit": orbit,
        "description": description,
    }
    result.update(kwargs)
    return result


def initialize_space_board_data() -> list:
    """初始化星际地图棋盘数据"""
    data = []
    
    current_id = 0
    
    # ===== 内环 (16个格子) =====
    orbit = OrbitType.INNER
    
    # 位置0: 星际补给站（起点）
    data.append(_create_special(
        current_id, "星际补给站", PropertyType.START,
        "路过获得3000金币，停留获得6000金币，随机赠送太空专属道具",
        orbit
    ))
    current_id += 1
    
    # 内环 - 太阳系街区
    data.append(_create_property(current_id, "水星", "太阳系", 1500, 100, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "宇宙事件", PropertyType.FATE,
        "触发专属随机事件", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "金星", "太阳系", 1500, 100, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际寻宝", PropertyType.CHANCE,
        "抽取增益buff、免过路费、金币礼包、稀有道具", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "火星", "太阳系", 2000, 150, orbit, PlanetGrade.RESOURCE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "时空黑洞", SpacePropertyType.BLACK_HOLE,
        "随机传送到地图任意位置，概率丢失金币或捡到星际宝藏", orbit
    ))
    current_id += 1
    
    # 内环 - 半人马座街区
    data.append(_create_property(current_id, "比邻星", "半人马座", 1800, 120, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际引力牢笼", PropertyType.JAIL,
        "只是路过引力牢笼，安全", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "半人马α", "半人马座", 1800, 120, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际金融空间站", SpacePropertyType.SPACE_STATION,
        "支持抵押星球、赎回资产、贷款、存款业务", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "半人马β", "半人马座", 2200, 180, orbit, PlanetGrade.RESOURCE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "宇宙事件", PropertyType.FATE,
        "触发专属随机事件", orbit
    ))
    current_id += 1
    
    # 内环 - 仙女座街区
    data.append(_create_property(current_id, "仙女座α", "仙女座", 2000, 150, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际征税", PropertyType.TAX,
        "缴纳星际税款", orbit,
        tax_type="galactic", tax_amount=800
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "仙女座β", "仙女座", 2000, 150, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    # ===== 中环 (22个格子) =====
    orbit = OrbitType.MIDDLE
    
    data.append(_create_special(
        current_id, "免费休息", PropertyType.FREE_PARKING,
        "免费休息区，无任何事件", orbit
    ))
    current_id += 1
    
    # 中环 - 天琴座街区
    data.append(_create_property(current_id, "织女星", "天琴座", 2500, 200, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际寻宝", PropertyType.CHANCE,
        "抽取增益buff、免过路费、金币礼包、稀有道具", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天琴座α", "天琴座", 2500, 200, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "宇宙事件", PropertyType.FATE,
        "触发专属随机事件", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天琴座β", "天琴座", 3000, 250, orbit, PlanetGrade.RESOURCE))
    current_id += 1
    
    # 中环 - 天鹅座街区
    data.append(_create_property(current_id, "天津四", "天鹅座", 2800, 220, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "时空黑洞", SpacePropertyType.BLACK_HOLE,
        "随机传送到地图任意位置，概率丢失金币或捡到星际宝藏", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天鹅座α", "天鹅座", 2800, 220, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际金融空间站", SpacePropertyType.SPACE_STATION,
        "支持抵押星球、赎回资产、贷款、存款业务", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天鹅座β", "天鹅座", 3300, 280, orbit, PlanetGrade.RESOURCE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "去引力牢笼", PropertyType.GO_TO_JAIL,
        "直接被送往引力牢笼", orbit
    ))
    current_id += 1
    
    # 中环 - 猎户座街区
    data.append(_create_property(current_id, "参宿四", "猎户座", 3200, 260, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "宇宙事件", PropertyType.FATE,
        "触发专属随机事件", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "猎户座α", "猎户座", 3200, 260, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际寻宝", PropertyType.CHANCE,
        "抽取增益buff、免过路费、金币礼包、稀有道具", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "猎户座β", "猎户座", 3800, 320, orbit, PlanetGrade.RARE))
    current_id += 1
    
    # 中环 - 天蝎座街区
    data.append(_create_property(current_id, "心宿二", "天蝎座", 3500, 290, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际征税", PropertyType.TAX,
        "缴纳星际税款", orbit,
        tax_type="galactic", tax_amount=1200
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天蝎座α", "天蝎座", 3500, 290, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "时空黑洞", SpacePropertyType.BLACK_HOLE,
        "随机传送到地图任意位置，概率丢失金币或捡到星际宝藏", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天蝎座β", "天蝎座", 4200, 360, orbit, PlanetGrade.RESOURCE))
    current_id += 1
    
    # ===== 外环 (22个格子) =====
    orbit = OrbitType.OUTER
    
    data.append(_create_special(
        current_id, "免费休息", PropertyType.FREE_PARKING,
        "免费休息区，无任何事件", orbit
    ))
    current_id += 1
    
    # 外环 - 双子座街区
    data.append(_create_property(current_id, "北河二", "双子座", 4000, 350, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "宇宙事件", PropertyType.FATE,
        "触发专属随机事件", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "北河三", "双子座", 4000, 350, orbit, PlanetGrade.COMMON))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际寻宝", PropertyType.CHANCE,
        "抽取增益buff、免过路费、金币礼包、稀有道具", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "双子座α", "双子座", 4800, 420, orbit, PlanetGrade.RARE))
    current_id += 1
    
    # 外环 - 太阳系高级区域
    data.append(_create_property(current_id, "木星", "太阳系", 4500, 400, orbit, PlanetGrade.RESOURCE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "时空黑洞", SpacePropertyType.BLACK_HOLE,
        "随机传送到地图任意位置，概率丢失金币或捡到星际宝藏", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "土星", "太阳系", 4500, 400, orbit, PlanetGrade.RESOURCE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际金融空间站", SpacePropertyType.SPACE_STATION,
        "支持抵押星球、赎回资产、贷款、存款业务", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天王星", "太阳系", 5000, 450, orbit, PlanetGrade.RARE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "去引力牢笼", PropertyType.GO_TO_JAIL,
        "直接被送往引力牢笼", orbit
    ))
    current_id += 1
    
    # 外环 - 仙女座高级区域
    data.append(_create_property(current_id, "仙女座γ", "仙女座", 5200, 470, orbit, PlanetGrade.RARE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "宇宙事件", PropertyType.FATE,
        "触发专属随机事件", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "仙女座δ", "仙女座", 5200, 470, orbit, PlanetGrade.RARE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际寻宝", PropertyType.CHANCE,
        "抽取增益buff、免过路费、金币礼包、稀有道具", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "仙女座ε", "仙女座", 5800, 520, orbit, PlanetGrade.RARE))
    current_id += 1
    
    # 外环 - 天琴座高级区域
    data.append(_create_property(current_id, "天琴座γ", "天琴座", 5500, 500, orbit, PlanetGrade.RARE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "星际征税", PropertyType.TAX,
        "缴纳星际税款", orbit,
        tax_type="galactic", tax_amount=2000
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天琴座δ", "天琴座", 5500, 500, orbit, PlanetGrade.RARE))
    current_id += 1
    
    data.append(_create_special(
        current_id, "时空黑洞", SpacePropertyType.BLACK_HOLE,
        "随机传送到地图任意位置，概率丢失金币或捡到星际宝藏", orbit
    ))
    current_id += 1
    
    data.append(_create_property(current_id, "天琴座ε", "天琴座", 6200, 560, orbit, PlanetGrade.RARE))
    current_id += 1
    
    return data


SPACE_BOARD_DATA = initialize_space_board_data()


def validate_space_board_data():
    """验证星际地图棋盘数据"""
    total = len(SPACE_BOARD_DATA)
    expected = SPACE_MAP_CONFIG["total_properties"]
    assert total == expected, f"星际地图应该有{expected}个格子，当前有{total}个"
    
    for i in range(total):
        assert SPACE_BOARD_DATA[i]["id"] == i, f"格子id不连续，位置{i}的id是{SPACE_BOARD_DATA[i]['id']}"
    
    print(f"星际地图数据验证通过！共{total}个格子")


def get_space_district_properties(district_name: str) -> list:
    """获取指定星系的所有星球"""
    return [p for p in SPACE_BOARD_DATA if p.get("district") == district_name]


def get_all_space_districts() -> list:
    """获取所有星系名称"""
    districts = set()
    for p in SPACE_BOARD_DATA:
        if p.get("district"):
            districts.add(p["district"])
    return sorted(list(districts))


def get_orbit_properties(orbit: str) -> list:
    """获取指定轨道的所有格子"""
    return [p for p in SPACE_BOARD_DATA if p.get("orbit") == orbit]


def get_orbit_range(orbit: str) -> tuple:
    """获取指定轨道的格子ID范围 (start, end)"""
    orbit_props = get_orbit_properties(orbit)
    if not orbit_props:
        return (0, 0)
    ids = [p["id"] for p in orbit_props]
    return (min(ids), max(ids))


if __name__ == "__main__":
    validate_space_board_data()
    print("所有星系:", get_all_space_districts())
    print("内环范围:", get_orbit_range(OrbitType.INNER))
    print("中环范围:", get_orbit_range(OrbitType.MIDDLE))
    print("外环范围:", get_orbit_range(OrbitType.OUTER))
