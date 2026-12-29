"""Domain knowledge tables: 64-hexagram profiles, trigram qualities, lost-item & life-number tools."""

from __future__ import annotations

import re
from typing import Any

from meihua_yishu.engine import TRIGRAMS, calculate_number_hexagram, calculate_time_hexagram

TRIGRAM_ONTOLOGY: dict[str, dict[str, Any]] = {
    "乾": {"virtue": "健", "nature": "天", "family": "父", "body": "首", "tags": ["創始", "主導", "剛健", "制度源頭"]},
    "坤": {"virtue": "順", "nature": "地", "family": "母", "body": "腹", "tags": ["承載", "支援", "包容", "供給"]},
    "震": {"virtue": "動", "nature": "雷", "family": "長男", "body": "足", "tags": ["啟動", "驚發", "事件觸發"]},
    "巽": {"virtue": "入", "nature": "風/木", "family": "長女", "body": "股", "tags": ["滲透", "傳播", "命令", "滲入"]},
    "坎": {"virtue": "陷", "nature": "水", "family": "中男", "body": "耳", "tags": ["風險", "險阻", "深流", "試煉"]},
    "離": {"virtue": "麗", "nature": "火", "family": "中女", "body": "目", "tags": ["光明", "辨識", "文明", "依附"]},
    "艮": {"virtue": "止", "nature": "山", "family": "少男", "body": "手", "tags": ["邊界", "停止", "固守", "收束"]},
    "兌": {"virtue": "說", "nature": "澤", "family": "少女", "body": "口", "tags": ["悅納", "協商", "交流", "說服"]},
}

READING_ORDER = [
    "本卦主旨",
    "卦辭",
    "彖傳",
    "大象",
    "六爻",
    "小象",
    "傳統注解",
    "梅花派生層",
    "案例層",
]

HEXAGRAM_KNOWLEDGE: dict[int, dict[str, Any]] = {
    1: {"gist_summary": "主動開創，自強不息；利正，不利剛亢。", "risk_note": "剛亢、自滿、只進不退。", "recommended_actions": ["立定原則", "主動開局", "保留止損機制"], "tags": ["開創", "領導", "健行"]},
    2: {"gist_summary": "承載順成，以柔成事；先迷後得主。", "risk_note": "過度被動、失去主見、承擔過量。", "recommended_actions": ["承接資源", "建立支援網", "先守後動"], "tags": ["承載", "配合", "滋養"]},
    3: {"gist_summary": "草創艱難，宜立基而勿躁進。", "risk_note": "初始混亂、資源未齊、急進失序。", "recommended_actions": ["先定分工", "建立秩序", "尋找主帥或支援"], "tags": ["草創", "艱難", "建制"]},
    4: {"gist_summary": "啟蒙求教，重在正教與去蔽。", "risk_note": "資訊不足、反覆求問、問題未定義。", "recommended_actions": ["先學習", "請益明師", "把問題問清楚"], "tags": ["啟蒙", "求教", "去蔽"]},
    5: {"gist_summary": "待時而進，以養德蓄勢為先。", "risk_note": "條件未足、躁進涉險、等待失焦。", "recommended_actions": ["蓄勢", "補足條件", "等待可渡之時"], "tags": ["等待", "蓄勢", "涉險"]},
    6: {"gist_summary": "爭訟不宜擴大，宜止爭求中。", "risk_note": "硬爭到底、證據不足、溝通破裂。", "recommended_actions": ["保留證據", "尋求調停", "止爭於早"], "tags": ["爭訟", "辨明", "調停"]},
    7: {"gist_summary": "用眾貴紀律，出師須正且有主帥。", "risk_note": "散漫用眾、名義不正、領導失序。", "recommended_actions": ["定紀律", "授權主帥", "確認出師名義"], "tags": ["組織", "紀律", "用眾"]},
    8: {"gist_summary": "結盟親比，重誠信與依附正道。", "risk_note": "遲疑不決、所附不正、信任不足。", "recommended_actions": ["審核盟友", "建立信任", "及早表態"], "tags": ["結盟", "親比", "信任"]},
    9: {"gist_summary": "小有積蓄，宜柔性約束與漸進。", "risk_note": "力量不足、控制過細、積累太慢。", "recommended_actions": ["累積小成果", "柔性管理", "暫不大舉"], "tags": ["小畜", "積累", "柔制"]},
    10: {"gist_summary": "履險如履虎尾，守禮審慎則亨。", "risk_note": "越界、失禮、冒犯權威。", "recommended_actions": ["守禮", "按程序走", "審慎表態"], "tags": ["履行", "禮法", "涉險"]},
    11: {"gist_summary": "上下交通，萬事順暢，但盛極須戒。", "risk_note": "安逸鬆懈、盛極轉衰、忽略小患。", "recommended_actions": ["把握通泰", "建立維持機制", "預防轉否"], "tags": ["通泰", "交流", "盛衰"]},
    12: {"gist_summary": "閉塞不通，君子守正待時。", "risk_note": "溝通斷裂、小人得勢、強攻無效。", "recommended_actions": ["守正", "修內功", "等待通道重開"], "tags": ["閉塞", "不通", "守正"]},
    13: {"gist_summary": "與人會同，宜公心與共同目標。", "risk_note": "私心結黨、目標不一、表面合作。", "recommended_actions": ["公開共識", "確認共同目標", "以公心聚人"], "tags": ["同人", "合作", "公心"]},
    14: {"gist_summary": "大有所成，宜持盈保泰，不可自滿。", "risk_note": "炫耀、自滿、資源濫用。", "recommended_actions": ["善用資源", "持盈保泰", "分配得當"], "tags": ["大有", "資源", "成功"]},
    15: {"gist_summary": "謙沖受益，低姿態反得通達。", "risk_note": "假謙、退讓過度、自我貶低。", "recommended_actions": ["低姿態", "守本分", "以謙得助"], "tags": ["謙", "受益", "低姿態"]},
    16: {"gist_summary": "先有準備而後安樂，忌逸樂過度。", "risk_note": "沉迷安逸、動員無序、期待落空。", "recommended_actions": ["先準備", "再動員", "節制享樂"], "tags": ["豫", "準備", "動員"]},
    17: {"gist_summary": "因時順勢，善於跟隨與調整。", "risk_note": "盲從、失去主見、隨錯對象。", "recommended_actions": ["辨別可隨之人", "順勢調整", "保留原則"], "tags": ["隨", "順勢", "調整"]},
    18: {"gist_summary": "積弊待治，宜整飭舊事、先治根本。", "risk_note": "舊弊腐壞、修補表面、拖延惡化。", "recommended_actions": ["清根源", "修制度", "承擔整治責任"], "tags": ["蠱", "整弊", "更新"]},
    19: {"gist_summary": "居上臨下，宜教養與照拂，慎終。", "risk_note": "機會近而不久、居高失察、照拂不足。", "recommended_actions": ["親臨現場", "照看細節", "預備衰退"], "tags": ["臨", "照拂", "管理"]},
    20: {"gist_summary": "觀照省察，以德化人、先觀己。", "risk_note": "只看不行、表演化、觀人不觀己。", "recommended_actions": ["先觀局", "樹立示範", "省察自身"], "tags": ["觀", "省察", "示範"]},
    21: {"gist_summary": "當斷則斷，以法度去阻隔。", "risk_note": "障礙卡住、法度不明、拖延決斷。", "recommended_actions": ["明確裁決", "建立規範", "清除阻隔"], "tags": ["噬嗑", "決斷", "法度"]},
    22: {"gist_summary": "文飾文明，外飾須本於實質。", "risk_note": "重外輕內、包裝過度、名實不符。", "recommended_actions": ["修飾形象", "補足內容", "文質相稱"], "tags": ["賁", "文飾", "形象"]},
    23: {"gist_summary": "剝落衰敗，宜守成、勿逆勢妄動。", "risk_note": "根基剝落、小人長、硬推擴張。", "recommended_actions": ["止損", "保核心", "暫停擴張"], "tags": ["剝", "衰退", "止損"]},
    24: {"gist_summary": "陽氣來復，宜回到正道，重新啟動。", "risk_note": "剛復未壯、重啟太急、舊病復發。", "recommended_actions": ["回正軌", "小步重啟", "恢復節律"], "tags": ["復", "回升", "重啟"]},
    25: {"gist_summary": "無妄即不妄作，守真則吉。", "risk_note": "妄動、虛假期待、意外災咎。", "recommended_actions": ["守真", "不妄作", "按事實行動"], "tags": ["無妄", "真誠", "守正"]},
    26: {"gist_summary": "大積大蓄，重節制、學養與待用。", "risk_note": "蓄而不用、力量失控、急於展現。", "recommended_actions": ["蓄養能力", "節制衝動", "等待大用"], "tags": ["大畜", "積蓄", "節制"]},
    27: {"gist_summary": "養生養德養人，入口與言語皆須慎。", "risk_note": "養錯方向、言語失當、貪口腹。", "recommended_actions": ["養正", "慎言", "檢查供給來源"], "tags": ["頤", "滋養", "慎口"]},
    28: {"gist_summary": "棟橈負重，局勢過壓，宜非常之策。", "risk_note": "結構過載、支撐不足、勉強承擔。", "recommended_actions": ["減壓", "更換支撐", "用非常之策"], "tags": ["大過", "過載", "非常"]},
    29: {"gist_summary": "重險之中求通，貴誠敬與習險。", "risk_note": "重複陷險、僥倖心理、預案不足。", "recommended_actions": ["反覆驗證", "建立預案", "誠實面對風險"], "tags": ["坎", "重險", "試煉"]},
    30: {"gist_summary": "依附光明，以明辨與文明自立。", "risk_note": "附錯對象、浮光掠影、焦躁外露。", "recommended_actions": ["明辨", "找穩定依託", "以文明成事"], "tags": ["離", "光明", "依附"]},
    31: {"gist_summary": "感應相通，利於關係建立與互感。", "risk_note": "情動失衡、誘惑過重、感而不正。", "recommended_actions": ["真誠互感", "穩住節奏", "辨別吸引來源"], "tags": ["咸", "感應", "關係"]},
    32: {"gist_summary": "長久之道，在於有常而不僵化。", "risk_note": "忽冷忽熱、僵守舊法、承諾無常。", "recommended_actions": ["建立長期節奏", "守常而調整", "確認承諾"], "tags": ["恆", "長久", "守常"]},
    33: {"gist_summary": "退避其鋒，保存實力，退中有守。", "risk_note": "不肯退、退而無守、誤判形勢。", "recommended_actions": ["避鋒芒", "保實力", "設定退守線"], "tags": ["遯", "退避", "保全"]},
    34: {"gist_summary": "力量正盛，宜守正，不可逞強。", "risk_note": "逞強、粗暴推進、力盛失正。", "recommended_actions": ["守正", "節制力量", "用強而不暴"], "tags": ["大壯", "力量", "守正"]},
    35: {"gist_summary": "進升明出，宜受命前行而不躁。", "risk_note": "升進太急、只求曝光、功名心重。", "recommended_actions": ["正面表現", "承命前進", "穩住節奏"], "tags": ["晉", "進升", "曝光"]},
    36: {"gist_summary": "光明受傷，宜韜光養晦、自保其明。", "risk_note": "明受抑、暴露招害、內心受傷。", "recommended_actions": ["低調", "保護核心", "等待明出之時"], "tags": ["明夷", "藏光", "自保"]},
    37: {"gist_summary": "家內有序，各安其位則吉。", "risk_note": "角色混亂、家內失序、內部治理弱。", "recommended_actions": ["分清角色", "整頓內務", "建立家法/團隊規範"], "tags": ["家人", "內治", "秩序"]},
    38: {"gist_summary": "乖離異向，求同存異，小事可成。", "risk_note": "分歧擴大、立場相背、大事難合。", "recommended_actions": ["求小同", "保留差異", "先做小事"], "tags": ["睽", "分歧", "求同"]},
    39: {"gist_summary": "行路艱難，宜反求諸己並求助賢者。", "risk_note": "前路受阻、硬闖無功、孤立無援。", "recommended_actions": ["求援", "繞行", "反省路徑"], "tags": ["蹇", "阻難", "求援"]},
    40: {"gist_summary": "解難釋結，先除險後安民。", "risk_note": "解而不徹底、舊患殘留、放鬆過早。", "recommended_actions": ["解除壓力", "清理殘局", "快速回穩"], "tags": ["解", "釋結", "解難"]},
    41: {"gist_summary": "有所減損，以成更大之益。", "risk_note": "錯減核心、吝於調整、短視節省。", "recommended_actions": ["減少消耗", "保留核心", "以損換益"], "tags": ["損", "減法", "節用"]},
    42: {"gist_summary": "增益向上，利於施惠與擴張。", "risk_note": "增長失控、惠而無序、過度擴張。", "recommended_actions": ["把握助力", "施惠得眾", "擴張但設界線"], "tags": ["益", "增長", "施惠"]},
    43: {"gist_summary": "決斷去惡，宜公開、果決且合法。", "risk_note": "暗中處理、決而不正、情緒決裂。", "recommended_actions": ["公開表態", "依法決斷", "去除不正因素"], "tags": ["夬", "決斷", "去邪"]},
    44: {"gist_summary": "猝然相遇，宜辨別來者，不可輕納。", "risk_note": "遇合不正、誘惑入局、界線鬆動。", "recommended_actions": ["辨別來意", "設界線", "不輕易承諾"], "tags": ["姤", "相遇", "警覺"]},
    45: {"gist_summary": "群聚會合，宜中心凝聚與祭享承諾。", "risk_note": "群聚無主、資源失序、承諾不足。", "recommended_actions": ["建立中心", "聚合資源", "明確共同承諾"], "tags": ["萃", "聚合", "中心"]},
    46: {"gist_summary": "積小而升，柔順上行，可漸進成長。", "risk_note": "急求大升、基礎未固、上行無階。", "recommended_actions": ["逐步上升", "累積台階", "尋找提攜"], "tags": ["升", "成長", "漸進"]},
    47: {"gist_summary": "受困受壓，宜守志、節言與內修。", "risk_note": "言多招困、資源被限、志氣受挫。", "recommended_actions": ["節言", "守志", "尋找出口"], "tags": ["困", "受壓", "守志"]},
    48: {"gist_summary": "汲井養人，制度常在，重更新機制。", "risk_note": "井壞不修、制度老化、資源可用不可及。", "recommended_actions": ["修復供給系統", "更新制度", "讓資源可達"], "tags": ["井", "供給", "制度"]},
    49: {"gist_summary": "改革變制，須得時、得信、得正。", "risk_note": "變而無信、急改無序、名義未正。", "recommended_actions": ["先建立正當性", "先取信再變制", "校準時間窗口"], "tags": ["革", "改革", "變制"]},
    50: {"gist_summary": "鼎新養賢，以文化與制度完成轉化。", "risk_note": "器不成用、新制不穩、重形式輕養成。", "recommended_actions": ["建立新制度", "養才養賢", "讓改革成器"], "tags": ["鼎", "鼎新", "制度"]},
    51: {"gist_summary": "震動驚懼，以警醒開新局。", "risk_note": "驚慌失措、突發衝擊、反應過度。", "recommended_actions": ["鎮定", "快速檢查風險", "把震動轉成啟動"], "tags": ["震", "驚醒", "啟動"]},
    52: {"gist_summary": "知止能止，當止則止，以定其身。", "risk_note": "該止不止、停滯僵化、界線不清。", "recommended_actions": ["停止不必要行動", "定心", "重畫邊界"], "tags": ["艮", "停止", "界線"]},
    53: {"gist_summary": "循序漸進，婚姻、遷移、事業皆宜漸。", "risk_note": "越級躁進、禮序不足、根基未穩。", "recommended_actions": ["按序推進", "重視禮法", "建立長期信用"], "tags": ["漸", "循序", "成長"]},
    54: {"gist_summary": "婚配不正或時序失衡，宜慎關係。", "risk_note": "名分不正、承諾失衡、關係錯位。", "recommended_actions": ["慎重承諾", "校正位置", "釐清關係名分"], "tags": ["歸妹", "關係", "名分"]},
    55: {"gist_summary": "盛大豐盈，盛時更要防昏蔽。", "risk_note": "盛極昏暗、看不見風險、過度鋪張。", "recommended_actions": ["把握高峰", "防止遮蔽", "預備轉折"], "tags": ["豐", "高峰", "盛大"]},
    56: {"gist_summary": "羈旅在外，宜守分、寡欲、重安全。", "risk_note": "客位不穩、冒進惹禍、缺少歸屬。", "recommended_actions": ["守分寸", "重安全", "少求多得"], "tags": ["旅", "客位", "移動"]},
    57: {"gist_summary": "以柔入事，反覆申命，漸透漸成。", "risk_note": "猶疑不決、命令不清、滲透太慢。", "recommended_actions": ["柔性推進", "反覆溝通", "深入細節"], "tags": ["巽", "滲透", "命令"]},
    58: {"gist_summary": "和悅相說，利溝通，但忌浮悅。", "risk_note": "口舌是非、取悅過度、承諾浮泛。", "recommended_actions": ["真誠溝通", "以悅納促成合作", "避免空口承諾"], "tags": ["兌", "喜悅", "交流"]},
    59: {"gist_summary": "渙散而後再聚，宜化解壅塞、凝心。", "risk_note": "人心渙散、資源流失、隔閡未解。", "recommended_actions": ["化解隔閡", "重新凝聚", "疏通壅塞"], "tags": ["渙", "渙散", "重聚"]},
    60: {"gist_summary": "節制有度，建立規範而不過苛。", "risk_note": "節制過苛、制度失人心、無度浪費。", "recommended_actions": ["建立規範", "節制資源", "保持彈性"], "tags": ["節", "規範", "節制"]},
    61: {"gist_summary": "內心誠信感通，利於信任與協作。", "risk_note": "信任破裂、外誠內虛、承諾不實。", "recommended_actions": ["先求內誠", "建立信任", "讓承諾可驗證"], "tags": ["中孚", "誠信", "感通"]},
    62: {"gist_summary": "小事可過，大事不可妄進。", "risk_note": "小過成大、超越本分、大事冒進。", "recommended_actions": ["小步修正", "不做大冒險", "謹慎收斂"], "tags": ["小過", "小事", "謹慎"]},
    63: {"gist_summary": "事已成而未可安，成功後更重維持。", "risk_note": "完成後鬆懈、秩序反覆、成中藏敗。", "recommended_actions": ["維持成果", "防止反覆", "做好收尾監控"], "tags": ["既濟", "完成", "維持"]},
    64: {"gist_summary": "事未成但可成，重收尾與辨位。", "risk_note": "次序錯亂、臨門失誤、未成即棄。", "recommended_actions": ["校正次序", "耐心收尾", "辨明位置"], "tags": ["未濟", "未成", "收尾"]},
}

TRIGRAM_INTERPRETATION: dict[str, dict[str, str]] = {
    "乾": {"nature": "天", "element": "金", "quality": "剛健、主動、開創、領導", "reading": "乾象重在原則、主導權與持續推進；過強時要防剛過而折。"},
    "兌": {"nature": "澤", "element": "金", "quality": "喜悅、溝通、交換、說服", "reading": "兌象重在人際互動、口舌表達與利益交換；過度時要防承諾過滿。"},
    "離": {"nature": "火", "element": "火", "quality": "明察、附麗、曝光、文明", "reading": "離象重在看清、呈現與依附條件；過旺時要防焦躁與表面化。"},
    "震": {"nature": "雷", "element": "木", "quality": "啟動、震動、驚醒、行動", "reading": "震象重在開始、突發與行動力；過急時要防驚動而失序。"},
    "巽": {"nature": "風", "element": "木", "quality": "入微、滲透、調整、順勢", "reading": "巽象重在溝通滲透、柔性推進與細節修正；過弱時要防猶疑。"},
    "坎": {"nature": "水", "element": "水", "quality": "險陷、流動、深處、反覆", "reading": "坎象重在風險、壓力與看不見的變數；宜重視預案與安全邊界。"},
    "艮": {"nature": "山", "element": "土", "quality": "停止、界線、穩定、沉著", "reading": "艮象重在止步、盤點與守住界線；停得住反而能保全力量。"},
    "坤": {"nature": "地", "element": "土", "quality": "承載、配合、滋養、包容", "reading": "坤象重在承接、資源與配合度；過度時要防被動與失去主見。"},
}

HEXAGRAM_INTERPRETATION: dict[int, tuple[str, str, str]] = {
    1: ("乾為天", "剛健開創", "適合立志、定原則、主動推進；忌剛愎與不知止。"),
    2: ("坤為地", "厚德承載", "宜順勢承接、累積資源、安定基礎；忌消極等待。"),
    3: ("水雷屯", "初創艱難", "事情初起多阻滯，宜先建秩序與支援系統。"),
    4: ("山水蒙", "啟蒙求教", "資訊不足或經驗未熟，宜先學習、請益、立規矩。"),
    5: ("水天需", "等待時機", "條件未齊時宜蓄勢，不急於冒險。"),
    6: ("天水訟", "爭議辨明", "有衝突與立場分歧，宜重證據、合約與溝通。"),
    7: ("地水師", "組織行動", "重在紀律、分工與領導，不宜散漫出兵。"),
    8: ("水地比", "親比結盟", "適合建立關係與合作，但要辨別可信對象。"),
    9: ("風天小畜", "小有蓄積", "力量尚小，宜累積細節、先求可控進展。"),
    10: ("天澤履", "謹慎履行", "身處上下分際，宜守禮、按規矩走。"),
    11: ("地天泰", "通泰交流", "上下相通，利於協作與開展，但要防盛極轉衰。"),
    12: ("天地否", "閉塞不通", "溝通阻隔，宜保守、修內功，暫不強攻。"),
    13: ("天火同人", "同道同行", "適合公開合作、建立共識與共同目標。"),
    14: ("火天大有", "資源豐盛", "資源在手，宜正當運用並避免炫耀失衡。"),
    15: ("地山謙", "謙退受益", "以謙和、低姿態、守本分取得長久支持。"),
    16: ("雷地豫", "順勢動員", "有動能與期待，宜先規劃再發動。"),
    17: ("澤雷隨", "隨勢而行", "跟隨正確節奏與對象，忌盲從。"),
    18: ("山風蠱", "整弊更新", "舊問題需修復，先清理根源再談成長。"),
    19: ("地澤臨", "接近管理", "機會漸近，宜親臨現場、照看細節。"),
    20: ("風地觀", "觀察審視", "先觀局勢與人心，慎下判斷。"),
    21: ("火雷噬嗑", "咬合決斷", "障礙需明確處理，適合用制度與規範解決。"),
    22: ("山火賁", "文飾修整", "重形象與包裝，但內容不可空。"),
    23: ("山地剝", "剝落衰退", "局勢削弱，宜止損、保存核心。"),
    24: ("地雷復", "回復轉機", "低處見生機，適合重新開始與修復節奏。"),
    25: ("天雷無妄", "真誠無妄", "不宜妄動，守正反而避禍。"),
    26: ("山天大畜", "大蓄待發", "資源可蓄，宜約束力量等待更大用途。"),
    27: ("山雷頤", "養正養口", "關注滋養、言語、制度供給與長期培養。"),
    28: ("澤風大過", "壓力過重", "責任或結構過載，宜減壓與調整支撐。"),
    29: ("坎為水", "重險習坎", "風險重疊，宜反覆驗證、避開僥倖。"),
    30: ("離為火", "光明附麗", "重在看見、依附與呈現；需找到穩定依託。"),
    31: ("澤山咸", "感應互動", "情感、人際與吸引力強，宜真誠感通。"),
    32: ("雷風恆", "長久守常", "利於長期承諾與穩定節奏，忌忽冷忽熱。"),
    33: ("天山遯", "退避保全", "退不是敗，宜避鋒芒、保留實力。"),
    34: ("雷天大壯", "強盛有節", "力量大但要守正，不可逞強。"),
    35: ("火地晉", "進升明顯", "有上升與曝光機會，宜正面表現。"),
    36: ("地火明夷", "明傷藏光", "光明受抑，宜低調守護核心價值。"),
    37: ("風火家人", "內部治理", "重家庭、團隊、制度與角色分工。"),
    38: ("火澤睽", "分歧求同", "觀點不一，宜求小同、保留差異。"),
    39: ("水山蹇", "阻難在前", "路不通時宜繞行、求援，不宜硬闖。"),
    40: ("雷水解", "解除鬆綁", "壓力可解，宜快速處理殘留問題。"),
    41: ("山澤損", "減損成益", "先減少消耗，反而利於長遠。"),
    42: ("風雷益", "增益推進", "有助力與增長，宜把握時機擴展。"),
    43: ("澤天夬", "決斷去邪", "需要明確決定與公開表態，忌拖延。"),
    44: ("天風姤", "遇合警覺", "突遇人事，機會與風險並存，宜設界線。"),
    45: ("澤地萃", "聚集合眾", "利於聚人聚資源，但要有中心與秩序。"),
    46: ("地風升", "漸進上升", "一步步累積向上，不宜急求大成。"),
    47: ("澤水困", "困境守志", "外在受限，宜守正、節用、尋找出口。"),
    48: ("水風井", "資源之井", "重在穩定供給、制度維護與共同資源。"),
    49: ("澤火革", "變革更新", "適合改制革新，但要有時機、名分與共識。"),
    50: ("火風鼎", "成器承新", "改革後需建立新秩序、新器用與新文化。"),
    51: ("震為雷", "震動驚醒", "突發震動帶來警醒，宜鎮定行動。"),
    52: ("艮為山", "止定守界", "停止、定心、守界線，先不亂動。"),
    53: ("風山漸", "漸進成就", "循序漸進，重禮法與長期信用。"),
    54: ("雷澤歸妹", "位置不正", "關係或名分不穩，宜慎重承諾。"),
    55: ("雷火豐", "豐盛高峰", "盛大但短暫，宜把握當下並預備轉折。"),
    56: ("火山旅", "在外暫居", "客位、移動、暫時性強，宜守分寸。"),
    57: ("巽為風", "柔入滲透", "以柔克剛、溝通滲透，重細節與耐心。"),
    58: ("兌為澤", "悅納交流", "利於溝通喜悅，但防口舌與過度取悅。"),
    59: ("風水渙", "渙散重聚", "散亂需重新凝聚，先化解隔閡。"),
    60: ("水澤節", "節制立度", "要有節制、界限、制度，過嚴亦不利。"),
    61: ("風澤中孚", "誠信感通", "信任是核心，內誠才能外應。"),
    62: ("雷山小過", "小事謹慎", "可小事有成，不宜大舉冒進。"),
    63: ("水火既濟", "已成防變", "事情成形後要防鬆懈與反覆。"),
    64: ("火水未濟", "未成待續", "尚未完成，需調整次序、耐心收尾。"),
}

LIFE_NUMBER_ALGORITHM_VERSION = "life-number-v1"

LIFE_NUMBER_ARCHETYPES: dict[int, dict[str, str]] = {
    1: {
        "title": "領導與獨立",
        "symbol": "亞當：陽性力量之源",
        "traits": "具備強烈開創力與帶動力，重視自主、決策與被尊重的感覺，適合開路、定方向、承擔主責。",
        "shadow": "容易固執與堅持己見，把他人建議理解成干涉，若缺少覺察，會形成關係上的孤立感。",
        "wellbeing": "壓力傾向多落在緊繃、抗拒與消化負擔；建議規律飲食、放慢節奏，必要時尋求專業醫療評估。",
        "color": "紅色",
        "hex": "#ef4444",
        "marker": "傾向下達指令",
        "marker_desc": "1 號常以行動代替防禦，沉默有時是在維護權威與主導權。",
        "advice": "學會放下與授權。接納他人意見不是削弱自己，而是讓領導力更完整。",
    },
    2: {
        "title": "配合與依賴",
        "symbol": "夏娃：關聯與共生",
        "traits": "擅長察言觀色、協調氣氛與維持關係，具備外交感與高度配合力。",
        "shadow": "為了和諧而隱藏真實自我，可能言不由衷，透過資訊交換與迎合來獲得安全感。",
        "wellbeing": "長期情緒壓抑時，需留意呼吸、鼻腔、胸口與生殖系統相關壓力訊號；此為保養提醒，不是診斷。",
        "color": "橙色",
        "hex": "#f97316",
        "marker": "好，都聽你的",
        "marker_desc": "迎合式防禦，藉由降低衝突換取不被排斥的安全距離。",
        "advice": "建立健康邊界。真實表達並不會破壞關係，反而能讓關係更清楚。",
    },
    3: {
        "title": "創意與感性",
        "symbol": "大小孩：藝術與表達",
        "traits": "富有赤子之心、審美與表達力，容易帶來靈感、趣味與創作能量。",
        "shadow": "自尊較敏感，受批評時可能迅速封閉或反擊，也可能表現任性與拖散。",
        "wellbeing": "情緒波動與過度用腦時，需留意頭痛、睡眠與神經緊繃；不適時應諮詢專業人員。",
        "color": "黃色",
        "hex": "#eab308",
        "marker": "我知道",
        "marker_desc": "阻斷式防禦，用來擋下批評，保護脆弱的內在孩童。",
        "advice": "把任性轉成作品，把感性導向可完成的創作節奏。",
    },
    4: {
        "title": "穩定與安全感",
        "symbol": "四平八穩：秩序與結構",
        "traits": "重視經驗、證據、秩序與資源管理，財務和感情多偏向穩健保守。",
        "shadow": "抗拒未知與重來，容易因安全感不足而延緩變動或反覆確認。",
        "wellbeing": "長期高警覺可能影響放鬆與睡眠品質；建議建立固定休息儀式並觀察身心訊號。",
        "color": "綠色",
        "hex": "#22c55e",
        "marker": "真的要做嗎？",
        "marker_desc": "質疑式防禦，藉由確認細節延緩不可控變動。",
        "advice": "理解變動也是秩序的一部分；先設安全邊界，再逐步調整。",
    },
    5: {
        "title": "自由與口才",
        "symbol": "口：冒險與多樣性",
        "traits": "追求自由、變化與感官體驗，擅長說服、交流、銷售與跨界移動。",
        "shadow": "害怕承諾與受限，面對定案時容易焦慮、迴避或保留退路。",
        "wellbeing": "能量多集中在喉部與表達，需留意喉嚨、氣管與上呼吸道壓力；此非醫療診斷。",
        "color": "藍色",
        "hex": "#3b82f6",
        "marker": "看看吧",
        "marker_desc": "迴避式防禦，為自己保留最大的撤退路徑。",
        "advice": "真正的自由來自內在定力。先選擇，再讓選擇打開更深的可能。",
    },
    6: {
        "title": "奉獻與關懷",
        "symbol": "心理治療師：療癒與負擔",
        "traits": "心地柔軟、照顧力強，能凝聚團隊、修復關係，也容易被需要。",
        "shadow": "過度承擔他人痛苦，難以拒絕，可能用付出換取被需要與不被拋棄的感覺。",
        "wellbeing": "長期扛責時需留意肩頸、背部與慢性緊繃；請把身體警訊視為休息提醒。",
        "color": "靛色",
        "hex": "#6366f1",
        "marker": "沒關係，我來就好",
        "marker_desc": "過度代勞防禦，透過被依賴確認自身價值。",
        "advice": "學會拒絕是高階慈悲。分清楚幫助、代替與控制。",
    },
    7: {
        "title": "分析與真理",
        "symbol": "數據探究：邏輯與直覺",
        "traits": "分析力強、追求真相、對資料敏銳，也常具備細膩直覺。",
        "shadow": "多疑與過度思考會造成行動癱瘓，週期性懶散往往來自腦內耗竭。",
        "wellbeing": "長期疑慮與恐懼時，需留意泌尿、腎氣與下焦壓力；不適請尋求醫療協助。",
        "color": "紫色",
        "hex": "#a855f7",
        "marker": "真的嗎？",
        "marker_desc": "挑戰式防禦，透過質疑取得智力優勢，也掩飾不信任。",
        "advice": "讓分析服務行動，而不是取代行動。信任可以從小承諾開始練習。",
    },
    8: {
        "title": "權力與商業",
        "symbol": "商業巨擘：物質與權力",
        "traits": "具備資源配置、商業判斷與執行力，容易在現實世界建立成果。",
        "shadow": "可能把關係利益化，過度計算投入產出，讓人感到冷硬或功利。",
        "wellbeing": "高壓備戰狀態會增加心血管與自律神經負擔；此為壓力提醒，不是診斷。",
        "color": "粉紅色",
        "hex": "#ec4899",
        "marker": "對我有什麼好處？",
        "marker_desc": "利益式防禦，用效率過濾人事物，避免情感失控。",
        "advice": "成功不只在數字，也在連結品質。練習柔軟，會讓權力更穩。",
    },
    9: {
        "title": "夢想與服務",
        "symbol": "夢想家：宏觀與進化",
        "traits": "視野宏大、使命感強，重視理想、服務與整體福祉，容易感召他人。",
        "shadow": "夢想若不落地，容易說多做少、眼高手低，或承諾超出實際能力。",
        "wellbeing": "能量外散時需留意免疫、疲勞與全身性壓力訊號；必要時請專業評估。",
        "color": "黃金色",
        "hex": "#fbbf24",
        "marker": "沒問題",
        "marker_desc": "補償式防禦，在評估可行性前先承諾，以換取當下的靈魂滿足。",
        "advice": "落地的夢想才是真正的創造。把願景拆成下一個可完成步驟。",
    },
}

LOST_ITEM_ALGORITHM_VERSION = "meihua-lost-item-v1"

LOCATION_TRIGRAM_HINTS: dict[str, dict[str, Any]] = {
    "乾": {"direction": "西北", "classical_places": ["高處", "樓台", "金石旁", "圓器中"], "modern_hints": ["高架", "頂層櫃", "金屬架", "圓盒", "行李上層", "帽盒"]},
    "坤": {"direction": "西南", "classical_places": ["田野", "倉廩", "土窖", "瓦器", "方器"], "modern_hints": ["地面", "收納箱", "衣櫃底", "床下", "紙箱", "方形盒"]},
    "震": {"direction": "東", "classical_places": ["山林", "叢棘", "鐘鼓", "鬧市", "大途"], "modern_hints": ["木架", "走道", "車內", "門邊", "會發聲的設備旁"]},
    "巽": {"direction": "東南", "classical_places": ["山林", "寺觀", "菜園", "木器內"], "modern_hints": ["書架", "木抽屜", "植物區", "通風處", "布袋", "背包側層"]},
    "坎": {"direction": "北", "classical_places": ["水邊", "溪井溝渠", "酒醋魚鹽之地"], "modern_hints": ["廚房流理台", "洗手台", "飲料區", "冰箱邊", "潮濕暗處"]},
    "離": {"direction": "南", "classical_places": ["廚房", "爐冶", "明窗", "文書旁", "煙火地"], "modern_hints": ["書桌", "窗邊", "螢幕旁", "充電區", "燈下"]},
    "艮": {"direction": "東北", "classical_places": ["山林", "近路邊", "岩石旁", "土穴"], "modern_hints": ["玄關", "鞋櫃", "牆角", "門邊", "階梯旁", "厚重包袋下層"]},
    "兌": {"direction": "西", "classical_places": ["澤畔", "敗垣破壁", "廢井缺沼"], "modern_hints": ["杯盤區", "破損袋", "化妝台", "口袋", "缺角容器", "雜物堆"]},
}

LOST_RELATION_RULES: dict[str, dict[str, Any]] = {
    "體剋用": {"summary": "可尋但偏遲，需要花力氣排查；不要太早放棄。", "recoverability": "medium", "confidence_delta": 0.58},
    "用剋體": {"summary": "不利快尋，外部干擾較強；先回溯路線與外部接觸點。", "recoverability": "low", "confidence_delta": 0.34},
    "體生用": {"summary": "物難見，常見於被遮住、包中包、夾層、暗格或視線盲區。", "recoverability": "medium_low", "confidence_delta": 0.47},
    "用生體": {"summary": "偏向易尋，像是被暫時放錯位置，先查最後活動區。", "recoverability": "high", "confidence_delta": 0.78},
    "比和": {"summary": "多半未離原區，偏向放錯位置或記憶偏差。", "recoverability": "high", "confidence_delta": 0.84},
    "未定": {"summary": "體用資料不足，先依方位與最後活動區搜尋。", "recoverability": "unknown", "confidence_delta": 0.45},
}

ITEM_HINTS: dict[str, list[str]] = {
    "耳機": ["充電區", "外套口袋", "包包側袋", "沙發縫", "床邊"],
    "鑰匙": ["玄關", "門邊", "車內", "外套口袋", "包包底層"],
    "證件": ["皮夾", "文件夾", "抽屜", "包內夾層"],
    "手機": ["充電線旁", "沙發", "床邊", "車上", "廁所或洗手台旁"],
    "杯": ["廚房", "飲水區", "辦公桌", "車內杯架"],
    "眼鏡": ["桌面", "床邊", "沙發縫", "浴室", "包包上層"],
    "USB": ["電腦旁", "文件堆", "筆電包", "抽屜", "小盒子"],
}

TRIGRAM_ELEMENTS = {trigram.name: trigram.element for trigram in TRIGRAMS.values()}
ELEMENT_GENERATES = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
ELEMENT_CONTROLS = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}


def relation_between(body_element: str, use_element: str) -> tuple[str, str]:
    """Compute Five-Phase relationship between Body (體) and Use (用) elements."""
    if not body_element or not use_element:
        return "未定", "體用五行資料不足，暫不作生剋判斷。"
    if body_element == use_element:
        return "比和", "體用同氣，代表條件較一致，適合穩定推進、維持合作與校準節奏。"
    if ELEMENT_GENERATES.get(body_element) == use_element:
        return "體生用", "我方能量外流，容易勞心勞力。宜先確認投入是否值得，避免過度消耗。"
    if ELEMENT_GENERATES.get(use_element) == body_element:
        return "用生體", "外部條件來生助我方，資源、貴人或機會較容易靠近。宜主動承接。"
    if ELEMENT_CONTROLS.get(body_element) == use_element:
        return "體剋用", "我方能掌握局勢，但需要花力氣處理阻力。宜有計畫地推進。"
    if ELEMENT_CONTROLS.get(use_element) == body_element:
        return "用剋體", "外部壓力較強，容易受制或受阻。宜先守、先減風險，再談進取。"
    return "未定", "五行關係未能判定，請回到卦辭、動爻與問題情境綜合看。"


def hexagram_knowledge(index: int) -> dict[str, Any]:
    """Return structured reading guidance and ontology metadata for a hexagram index."""
    if index not in HEXAGRAM_KNOWLEDGE:
        raise ValueError(f"hexagram index must be 1..64, got {index}")
    return {
        "king_wen_no": index,
        "chapter_group": "上經" if index <= 30 else "下經",
        "reading_order": READING_ORDER,
        **HEXAGRAM_KNOWLEDGE[index],
    }


def hexagram_theme(index: int) -> dict[str, Any]:
    """Return combined theme and knowledge profile for a hexagram index."""
    if index not in HEXAGRAM_INTERPRETATION:
        raise ValueError(f"hexagram index must be 1..64, got {index}")
    name, theme, guidance = HEXAGRAM_INTERPRETATION[index]
    knowledge = hexagram_knowledge(index)
    return {
        "index": index,
        "name": name,
        "theme": theme,
        "guidance": guidance,
        "gist_summary": knowledge["gist_summary"],
        "risk_note": knowledge["risk_note"],
        "recommended_actions": knowledge["recommended_actions"],
        "tags": knowledge["tags"],
        "chapter_group": knowledge["chapter_group"],
    }


def calculate_life_number(value: str) -> dict[str, Any]:
    """Compute Pythagorean/Numerological digit reduction (1-9) with trace."""
    digits = re.findall(r"\d", value or "")
    if not digits:
        raise ValueError("請輸入至少一個數字")
    first_sum = sum(int(item) for item in digits)
    steps = [f"提取數字：{''.join(digits)}", f"第一層加總：{first_sum}"]
    current = first_sum
    while current > 9:
        current = sum(int(item) for item in str(current))
        steps.append(f"河洛收斂：{current}")
    archetype = LIFE_NUMBER_ARCHETYPES[current]
    return {
        "algorithm_version": LIFE_NUMBER_ALGORITHM_VERSION,
        "input": value,
        "digits": digits,
        "digit_sum": first_sum,
        "life_number": current,
        "archetype": archetype,
        "rule_trace": steps,
        "disclaimer": "生命靈數屬自我觀察與文化詮釋工具；身心健康欄位為壓力傾向提醒，不構成醫療診斷。",
    }


def item_specific_hints(item_name: str) -> list[str]:
    """Match common household items to physical search spots."""
    normalized = item_name.strip().lower()
    for key, hints in ITEM_HINTS.items():
        if key.lower() in normalized:
            return hints
    return []


def lost_item_confidence(relation: str, theft_suspected: str, has_last_seen: bool) -> float:
    """Estimate deterministic rule consistency score for a lost-item inquiry."""
    base = float(LOST_RELATION_RULES.get(relation, LOST_RELATION_RULES["未定"])["confidence_delta"])
    if has_last_seen:
        base += 0.06
    if theft_suspected == "yes":
        base -= 0.12
    return max(0.05, min(0.92, round(base, 2)))


def build_search_actions(
    *,
    item_name: str,
    location_hint: dict[str, Any],
    relation: str,
    last_seen_context: str,
) -> list[str]:
    """Generate ordered physical search steps from trigram and item heuristics."""
    actions: list[str] = []
    if last_seen_context:
        actions.append(f"先回到最後看見的地方：{last_seen_context}，沿著離開路線倒查。")
    else:
        actions.append("先從最後活動區半徑 2 到 3 公尺內查起。")

    modern_hints = location_hint.get("modern_hints", [])
    if modern_hints:
        actions.append(f"優先搜尋象意位置：{'、'.join(modern_hints[:5])}。")

    hints = item_specific_hints(item_name)
    if hints:
        actions.append(f"依物品特性加查：{'、'.join(hints)}。")

    if relation == "體生用":
        actions.append("重點查被遮住、夾層、包中包、盒內、文件下方。")
    elif relation == "用剋體":
        actions.append("若第一輪未找到，回想是否曾帶出門、借人、放到公共區域。")
    elif relation == "比和":
        actions.append("不要先往遠處想，先查原本應該放的位置與相鄰容器。")
    else:
        actions.append("照方位與場所提示做兩輪搜尋，再決定是否擴大範圍。")
    return actions


def theft_warning(theft_suspected: str) -> list[str]:
    """Emit safety disclaimer when theft is suspected."""
    if theft_suspected != "yes":
        return ["未啟用疑似盜取插件；本結果以梅花失物象意為主。"]
    return [
        "你已標示懷疑被拿走；MVP 只能提示風險，不能判定他人行為。",
        "若物品重要或涉及安全，請同時採取現實查證：監視器、遺失登記、報警或停用卡片。",
    ]


def analyze_lost_item(
    *,
    item_name: str = "",
    method: str = "one_number",
    numbers: list[int] | None = None,
    chronology: dict[str, Any] | None = None,
    last_seen_context: str = "",
    theft_suspected: str = "unspecified",
) -> dict[str, Any]:
    """Run full deterministic lost-item hexagram casting and spatial analysis."""
    hour_seed = chronology["hour_num"] if chronology else 1
    nums = numbers or []
    if method == "meihua_time":
        if not chronology:
            raise ValueError("chronology is required for meihua_time lost-item casting")
        result = calculate_time_hexagram(
            int(chronology["lunar_year_num"]),
            int(chronology["lunar_month_num"]),
            int(chronology["lunar_day_num"]),
            int(chronology["hour_num"]),
            algorithm_version=LOST_ITEM_ALGORITHM_VERSION,
        )
    elif method == "one_number":
        if not nums:
            raise ValueError("numbers[0] is required for one_number")
        n = int(nums[0])
        result = calculate_number_hexagram(
            n,
            hour_seed,
            n + hour_seed,
            method_label="lost_item_one_number",
            algorithm_version=LOST_ITEM_ALGORITHM_VERSION,
        )
    elif method == "two_numbers":
        if len(nums) < 2:
            raise ValueError("numbers[0] and numbers[1] are required for two_numbers")
        a, b = int(nums[0]), int(nums[1])
        moving_seed = int(nums[2]) if len(nums) >= 3 else a + b + hour_seed
        result = calculate_number_hexagram(
            a,
            b,
            moving_seed,
            method_label="lost_item_two_numbers",
            algorithm_version=LOST_ITEM_ALGORITHM_VERSION,
        )
    else:
        raise ValueError("method must be meihua_time, one_number, or two_numbers")

    body = result["body_use"]["body_trigram"]
    use = result["body_use"]["use_trigram"]
    relation, relation_note = relation_between(
        TRIGRAM_ELEMENTS.get(body, ""),
        TRIGRAM_ELEMENTS.get(use, ""),
    )
    moving_line = result["moving_line"]
    location_trigram = (
        result["changed_hexagram"]["lower_name"]
        if moving_line <= 3
        else result["changed_hexagram"]["upper_name"]
    )
    location_hint = LOCATION_TRIGRAM_HINTS[location_trigram]
    rule = LOST_RELATION_RULES[relation]

    interpretation = {
        "engine": LOST_ITEM_ALGORITHM_VERSION,
        "question_type": "lost_item",
        "item_name": item_name,
        "body_trigram": body,
        "use_trigram": use,
        "relation": relation,
        "relation_note": relation_note,
        "recoverability": rule["recoverability"],
        "summary": rule["summary"],
        "location_trigram": location_trigram,
        "location_hint": location_hint,
        "search_actions": build_search_actions(
            item_name=item_name,
            location_hint=location_hint,
            relation=relation,
            last_seen_context=last_seen_context,
        ),
        "confidence": lost_item_confidence(
            relation,
            theft_suspected,
            bool(last_seen_context),
        ),
        "confidence_note": "此為規則一致度分數，不代表占驗真實率。",
        "warnings": [
            "本結果屬傳統象意判讀與軟體化搜尋建議。",
            *theft_warning(theft_suspected),
        ],
    }
    result["lost_item_interpretation"] = interpretation
    return result
