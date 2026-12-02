#!/usr/bin/env python3
"""按 A 版风格批量生成面试题配图。

A 版 = 2026-11-27 选定的风格（笔记规范.md §6）：
- viewBox 0 0 680 420，米白底 #F1EFE8 + 圆角 12
- title / desc / style 三件套
- 总标题 13px 紫色 #26215C；分区标题 11px；正文 9-10px
- 分区整块浅色填充（50 级）+ 色系描边 0.5px；白底只用于分区内小节点
- 600 级只用于描边/箭头，不用于文字
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).parent

PALETTE = {
    'teal':   ('#E1F5EE', '#0F6E56', '#04342C'),
    'blue':   ('#E6F1FB', '#185FA5', '#0C447C'),
    'amber':  ('#FAEEDA', '#854F0B', '#412402'),
    'red':    ('#FCEBEB', '#A32D2D', '#501313'),
    'purple': ('#EEEDFE', '#534AB7', '#26215C'),
    'gray':   ('#F1EFE8', '#5F5E5A', '#2C2C2A'),
}


def svg(filename, title, desc, regions, conclusion, evidence, arrows=None):
    """regions: list of (color_key, heading, [lines])"""
    e = escape
    body = [
        '<svg viewBox="0 0 680 420" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">',
        f'<title>{e(title)}</title>',
        f'<desc>{e(desc)}</desc>',
        '<style>text { font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif; }</style>',
        '<defs>',
        '<marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M2 1L8 5L2 9" fill="none" stroke="#534AB7" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>',
        '</marker>',
        '</defs>',
        '<rect x="0" y="0" width="680" height="420" rx="12" fill="#F1EFE8"/>',
        f'<text x="40" y="26" font-size="13" font-weight="500" fill="#26215C">{e(title)}</text>',
    ]

    n = len(regions)
    top, bottom = 42, 316
    gap = 10
    h = (bottom - top - gap * (n - 1)) / n

    for i, (color, heading, lines) in enumerate(regions):
        y = top + i * (h + gap)
        fill, stroke, text = PALETTE[color]
        body.append(
            f'<rect x="40" y="{y:.0f}" width="600" height="{h:.0f}" rx="8" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>'
        )
        body.append(
            f'<text x="56" y="{y + 20:.0f}" font-size="11" font-weight="500" fill="{text}">{e(heading)}</text>'
        )
        for j, line in enumerate(lines):
            ly = y + 40 + j * 17
            if ly > y + h - 6:
                break
            c = '#5F5E5A' if line.startswith('·') else text
            t = line[1:] if line.startswith('·') else line
            body.append(f'<text x="56" y="{ly:.0f}" font-size="9" fill="{c}">{e(t)}</text>')

    if arrows:
        for x1, y1, x2, y2, label in arrows:
            body.append(
                f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="#534AB7" '
                f'stroke-width="1.5" marker-end="url(#ar)"/>'
            )
            if label:
                body.append(
                    f'<text x="{(x1+x2)/2:.0f}" y="{y1-7}" font-size="9" fill="#534AB7" '
                    f'text-anchor="middle">{e(label)}</text>'
                )

    body.append(f'<text x="40" y="348" font-size="11" font-weight="500" fill="#26215C">{e(conclusion)}</text>')
    body.append(f'<text x="40" y="372" font-size="9" fill="#5F5E5A">{e(evidence)}</text>')
    body.append('</svg>')

    (OUT / filename).write_text('\n'.join(body) + '\n', encoding='utf-8')
    return filename


def build():
    made = []

    # ---------- 架构篇 A1-A10 ----------
    made.append(svg('A1-父子图分层.svg', '父图只分流，子图才干活',
        '父图是编排者，只做意图识别与跳转；五个意图各有落点，业务在子图里执行。',
        [('blue', '入口层 · route 节点', [
            '五类意图：chitchat / recommendation_plan / claim / human_handoff / fallback',
            'with_structured_output(RouteResult) 强制结构化，intent 是五值 Literal',
            '寒暄正则前置命中直接回固定短句，不发起模型调用']),
         ('purple', '编排层 · Command 跳转', [
            'Command(update={...}, goto=intent)：改状态与跳转一次完成',
            'update 写 previous_workflow / active_workflow，跳转靠 goto',
            '条件边做不到「跳转同时写状态」，所以主跳转不用条件边']),
         ('teal', '业务层 · 子图各自演进', [
            '闲聊子图：短回复 + 3 轮封顶 + 引导回业务',
            '顾问子图：create_agent + 3 个工具 + 方案 interrupt',
            'claim / human_handoff 是占位节点，理赔与投保未落地'])],
        '职责隔离是主线：入口只有一个，业务各自独立。',
        '课堂文档口径：先接入闲聊与保险顾问两个子 Agent，其余为占位。'))

    made.append(svg('A2-子图与节点清单.svg', '父图六个节点，真正带模型的是两个',
        '父图节点清单与各自职责，区分已落地子图、占位节点和兜底节点。',
        [('teal', '已落地 · 有模型', [
            'chitchat → ChitChatAgent，单节点 handle_chitchat',
            'recommendation_plan → insurance_advisor，create_agent 生成 Graph']),
         ('amber', '占位 · 待接入', [
            'claim → 理赔咨询，文档里留作作业',
            'human_handoff → 转人工，普通节点',
            '投保流程在业务清单里但课堂文档未落地']),
         ('red', '兜底 · 无业务', [
            'fallback → 意图识别异常或无匹配时的最终落点',
            '只返回引导性文案，不写 State、不调工具'])],
        '接入范围是「两个子 Agent + 一个兜底」，不要把占位说成已实现。',
        '项目现状：投保已补 enrollment 子图（确定性图），见决策 0002。'))

    made.append(svg('A3-闲聊子图与计数.svg', '闲聊子图：三句话封顶，还要把人带回业务',
        '闲聊的定位、提示词边界与轮次保护机制。',
        [('blue', '定位与提示词', [
            '只处理与保险无关的普通聊天，回复最多两句话',
            '不假装有个人经历、情感、实时信息或外部能力',
            '不答医疗 / 法律 / 投资高风险建议，超出能力如实说']),
         ('amber', '轮次保护 · MAX_CHITCHAT_COUNT=3', [
            '从 State 取 chitchat_count，上一轮非 chitchat 则归零',
            '寒暄命中只写回、不自增——打招呼不算「缠着聊」',
            '达到 3 轮不再调模型，回固定话术「买点保险吧哥，别聊了！」']),
         ('teal', '与 route 的分工', [
            'route 正则命中寒暄 → 固定短句，不进闲聊节点',
            '需要模型组织的开放式非业务对话 → 才进闲聊子图',
            '同一份 social.py 正则两处共用，避免路由与子图判断错位'])],
        '限流的目的不是省钱，是让对话始终朝业务走。',
        '计数超限后继续 +1，不截断——只判断「是否超过 3」。'))

    made.append(svg('A4-为何拆父子图.svg', '一个 Agent 扛六种职责，提示词和工具会互相干扰',
        '单一 Agent 与父子图在耦合度、可维护性、成本上的对比。',
        [('red', '单一 Agent 的问题', [
            '闲聊 / 咨询 / 推荐 / 理赔 / 转人工的提示词全塞一起，互相干扰',
            '工具数量上去后模型选错概率上升',
            '改一个流程容易动到别的流程']),
         ('teal', '拆开之后的收益', [
            '父图稳定分流，子图各带自己的提示词与工具',
            '闲聊只要短回复和引导，顾问挂产品 / 条款 / 方案三个工具',
            '新业务只加一个子图节点，不动父图编排']),
         ('gray', '代价 · 要如实说', [
            '节点变多，跳转关系要维护',
            '意图识别本身成为单点：判错就进错流程',
            '跨子图状态要靠共享字段显式设计，不能指望隐式传递'])],
        '拆的理由是职责边界，不是「看起来更高级」。',
        '成本取向：企业常用微调小模型做意图识别，项目暂用 DeepSeek 代替。'))

    made.append(svg('A5-状态流转.svg', 'State 是跨工作流唯一的共享白板',
        'messages、工作流字段、闲聊计数与引用旁路在父子图间的流转。',
        [('blue', '全量共享字段', [
            'messages：用户提问、历史回复、工具结果全链路共享',
            'previous_workflow / active_workflow：理解追问与话题延续',
            'chitchat_count：闲聊轮次，跨轮累计']),
         ('purple', '父子图如何不互相覆盖', [
            '同一 thread_id 下，父子图靠 checkpoint_ns 隔离快照',
            '子图编译 checkpointer=True，运行时继承父图检查点',
            '子图不接收主 checkpointer 实例']),
         ('amber', '旁路字段 · additional_info', [
            '带 reducer，按 AI 消息 id 合并引用字典',
            '不写进 messages，避免污染对话记忆',
            '流结束后 aupdate_state 回写，历史读取再按 id 回填'])],
        '共享靠字段约定，隔离靠命名空间，两者不能混为一谈。',
        '项目现状：状态是混合式共享，不是所有子图都用同一套 schema。'))

    made.append(svg('A6-父图八节点与跳转.svg', '父图八个节点，静态边只有三条',
        '父图的节点规模、静态边与 Command 动态跳转的边界。',
        [('blue', '静态边 · 写在图结构里', [
            'START → router；各业务节点 → END',
            'recommendation_plan → post_recommendation',
            '静态边表达「无论如何都要走」的固定流向']),
         ('purple', '动态跳转 · Command(goto=)', [
            'router 识别意图后 goto 到对应业务节点',
            'post_recommendation 判定本轮是否新建方案，决定进投保还是 END',
            'goto 能在跳转同时 update 状态，条件边做不到']),
         ('teal', '为什么要这样切', [
            '父图按用户意图切节点，不按函数切',
            '不可逆操作独立成节点（confirm / issue）',
            '节点 = 状态写入单位，一个节点负责一组字段'])],
        '固定流向用边，业务判断用 Command，别混着写。',
        '实测：父图 8 节点，静态边 4 条，其余跳转全走 Command。'))

    made.append(svg('A7-意图守卫.svg', 'guard_intent 看的是 State，不是用户措辞',
        '路由层守卫的判据、两类纠偏动作与设计原因。',
        [('blue', '判据来源', [
            '只读 current_plan_id / enrollment_stage 两个 State 字段',
            '不看用户措辞——「帮我投保」是否成立取决于有没有方案',
            '把确定性判断交给代码，不交给概率模型']),
         ('amber', '纠偏一 · 没有方案', [
            'intent=enrollment 且无已保存方案 → 改道 recommendation_plan',
            '理由：让 enrollment 空跑一趟，用户被拒一次才知道方向错',
            '在路由层改道，用户感受是「被引导」而非「被拒绝」']),
         ('teal', '纠偏二 · 已出单', [
            'intent=enrollment 且 stage=ENROLLED → 不改道，放行',
            '让 enrollment 明确告知「保过了」并展示保单',
            '用户想听到确认，不是被悄悄支开'])],
        '意图对不对取决于业务状态，所以守卫只能在路由层。',
        '代价：路由层开始承担业务判断，新增工作流要同步维护规则。'))

    made.append(svg('A8-投保三道门.svg', '投保边界用三道门，各自防不同失效',
        '从路由守卫到数据库对账再到人工确认的三层防线。',
        [('blue', '第一道 · router 守卫', [
            '读 State 快照，轻量无 I/O',
            '防「意图与业务状态不匹配」',
            '局限：快照可能过期']),
         ('purple', '第二道 · load_plan 对账', [
            'reconcile_stage 用 insurance_plans.status 覆盖 State',
            '防快照过期与越权——用户可能在页面直接改方案',
            '数据库是唯一真相，State 只是快照']),
         ('teal', '第三道 · confirm + 版本锁', [
            'interrupt 展示待投保项与合计保费',
            'pending_enroll 冻结快照 + expected_version 乐观锁',
            '批准后才进 issue，单事务出单'])],
        '三道门不是重复校验，是分别防错配、过期、误授权。',
        '版本冲突返回 409，提示重新确认——用户确认的是哪一版就只出哪一版。'))

    made.append(svg('A9-混合式状态共享.svg', '状态共享是混合式，不是全量同 schema',
        '不同子图共享 State 的范围不同，以及 additional_info 为什么走旁路。',
        [('blue', '全量共享 · chitchat / enrollment', [
            'StateGraph(InsuranceAgentState) 用同一套 schema',
            '子图直接读写多个业务字段',
            '适合需要跨节点传递多个状态的确定性图']),
         ('teal', '只共享 messages · 推荐子图', [
            'create_agent 未传 state_schema，只共享 messages',
            'ReAct 循环关心的是对话上下文，不是业务字段',
            '把编排权交给模型，就别指望它维护结构化字段']),
         ('amber', '旁路写回 · additional_info', [
            '工具内 get_stream_writer() 发 SSE 事件',
            'chat/service.py 用 aupdate_state 按 AI 消息 id 写回父图 State',
            '原因：工具执行时拿不到最终消息 id，只能事后绑定'])],
        '共享范围跟子图类型走：确定性图给全量，ReAct 只给消息。',
        '实测：65 个 checkpoint 里没有任何 custom channel。'))

    made.append(svg('A10-出单不做成工具.svg', '出单不注册成工具，模型在物理上就看不到它',
        '写「意图」与写「权益」两条写路径的待遇差异。',
        [('teal', '写意图 · 做成工具，带 interrupt', [
            'save_insurance_plan 写方案，可改可删',
            '内部挂 interrupt，方案草稿先以确认卡交给用户',
            'approve 之后才真正落库']),
         ('red', '写权益 · 不做成工具', [
            'issue_plan 只是 InsurancePlanService 的方法',
            '不在 tools.py，模型看不到，无法自主调用',
            '唯一调用点：issue 节点的 approve 分支']),
         ('gray', '前置条件由代码判定', [
            '阶段必须是 ENROLL_CONFIRM',
            'pending_enroll 有冻结快照',
            'expected_version 与库里一致'])],
        '写「意图」可以交给模型，写「权益」不行。',
        '保单没有删除接口，误调用不可逆——这是这条线的根因。'))

    # ---------- RAG 篇 R1-R11 ----------
    made.append(svg('R1-RAG全链路.svg', 'Agentic RAG：检索封装成工具，由模型决定是否用',
        '从主图路由到条款落库的五步链路。',
        [('blue', '第一步 · 主图路由', [
            'HumanMessage 写入 messages，进 route 节点',
            '识别 intent=recommendation_plan 后 Command 跳子图',
            '父图全程不参与检索']),
         ('purple', '第二步 · 子图自主决策', [
            'create_agent 的 1 个 LLM 节点挂 3 个工具',
            '画像不全 → 只追问不调工具',
            '查产品 / 查条款 / 存方案由模型自己判断']),
         ('teal', '第三到五步 · 检索与回流', [
            'retrieve 四层：双路召回 → 去重 → 回查父块 → 组装',
            '方案生成后 interrupt 确认，resume 后落库',
            'astream_events v3 推文本与引用，引用按消息 id 回写 State'])],
        '固定流程 RAG 会做无效检索；Agentic 把检索权交给模型。',
        '每个事实陈述后紧跟 [ref-001]，合规要求可溯源。'))

    made.append(svg('R2-离线入库流水线.svg', '入库四步：每一步都在补上一步留下的缺陷',
        '解析 → 优化 → 切分 → 双库存储的流水线与幂等机制。',
        [('blue', '解析与优化', [
            'MinerU Precision 模式解析条款 PDF（10 份，40-75 页）',
            '不用 pypdf：按文本流抽会丢表格行列关系',
            '大模型优化标题层级，提示词明确「不要修改保险条款」']),
         ('purple', '切父子块', [
            '父块 MarkdownHeaderTextSplitter 按 # ~ #### 切，一个小节一块',
            '子块 RecursiveCharacterTextSplitter，chunk_size=500 / overlap=50',
            '章节路径拼进子块正文前缀']),
         ('teal', '双库存储与幂等', [
            '子块带 product_id / parent_id 入 Milvus',
            '父块带 section_path / content 入 PostgreSQL',
            '按 product_id 先删后写，整条链路幂等'])],
        '解析丢结构→优化补标题→切分拆粒度→双库各存所长。',
        'MinerU 单文件超时 300 秒；单产品失败记录后继续，不整批中断。'))

    made.append(svg('R3-混合检索与重排.svg', '混合检索、切分与父子块各自解决什么',
        '加载、切分、父子块、混合检索与稠密检索的设计取舍。',
        [('blue', '加载与切分', [
            '复杂 PDF 多表格，必须 MinerU 先转 Markdown',
            '父块按标题结构切，保证每块一个条款',
            '子块定长递归切，章节路径做前缀']),
         ('purple', '父子块为什么分开存', [
            '子块小、语义纯 → 检索准；父块大、上下文全 → 回答完整',
            '子块不是索引，是多对一语义投影',
            '没把父块冗余进向量库：重复向量影响精度也增加存储']),
         ('teal', '混合检索与重排', [
            'dense 语义 + sparse BM25 中文分词，两路互补',
            'gte-rerank-v2 逐条打分，把正确答案从 3-8 位顶上来',
            'product_id 过滤限定当前产品，防条款串味'])],
        '块大精度低、块小上下文缺——父子块把两个目标拆开。',
        '项目现状：reranker 与 ranker 二选一，不是「先 RRF 再重排」。'))

    made.append(svg('R4-子块映射父块.svg', '子块回挂父块：顺序是相关性，不能丢',
        '从向量召回的子块还原完整条款父块的四步。',
        [('blue', '第一步 · 取 parent_id', [
            '从每个子块 metadata 取 parent_id',
            'dict.fromkeys 按召回顺序去重',
            '顺序即相关性，去重不能打乱']),
         ('purple', '第二步 · 批量回查', [
            'parent_ids 列表批量调 list_by_ids 查 PostgreSQL',
            '查不到召回就返回空列表',
            '一次批量，不是逐条查，减少往返']),
         ('teal', '第三四步 · 建映射再重排', [
            '建 {str(parent.id): parent} 映射表',
            '按 parent_ids 顺序遍历映射表组装',
            'DB 查询不保序，必须手动重排保留相关性'])],
        '回挂父块不是附加信息，是把「命中」变成「可用答案」。',
        '父块带回 section_path / clause_name / content，供 LLM 与前端展示。'))

    made.append(svg('R5-父子块切分理由.svg', '大块完整但糊，小块精准但碎',
        '切块大小的天然矛盾与父子块的分工。',
        [('red', '单级大块的问题', [
            '「责任免除」整节当一个 chunk：语义完整但噪音大',
            '语义被稀释，检索精度低',
            '召回的是「一整章」，模型要自己找答案']),
         ('amber', '单级小块的问题', [
            '递归切小后检索精准',
            '但单看子块可能缺上下文，回答不完整',
            '用户拿到片段，看不出是哪一款哪一项']),
         ('teal', '父子块 · 两个目标拆开', [
            '小的子块进向量库负责「找得准」',
            '大的父块进数据库负责「给得全」',
            '召回子块后回挂父块补上下文'])],
        '备选方案是向量库同时存父块字段，但重复向量影响精度与存储。',
        '父块结构感知按标题切，子块定长递归切——两者算法不同。'))

    made.append(svg('R6-嵌入与向量字段.svg', '嵌入维度和向量字段：先把口径说清楚',
        'Milvus schema 字段、双向量设计与嵌入口径不一致的现实。',
        [('blue', '子块与 Milvus 字段', [
            '子块：id / parent_id / content / product_id',
            'Milvus：text / pk / dense / sparse / product_id / parent_id',
            'vector_field=[dense, sparse]，稠密与稀疏由 LangChain 生成']),
         ('purple', '稠密检索怎么做', [
            '文本用 embedding 映射成向量，按相似度找最近邻',
            '「肝炎」能匹配「既往症」——这是关键词检索做不到的',
            '编号、金额这类精确匹配反而弱于 BM25']),
         ('amber', '口径不一致要如实说', [
            '入库脚本 / Notebook：Ollama qwen3-embedding:0.6b，dimensions=1024',
            'app.rag 模块：DashScope text-embedding-v4，没写维度',
            '两处提供方不同，文档没解释替换原因']),
        ],
        '同一套库内入库与检索必须用同一模型，否则向量空间不一致。',
        '面试时说明差异比掩盖更可信——这是真实项目的常态。'))

    made.append(svg('R7-RRF与reranker.svg', 'RRF 和 reranker 是二选一，不是两步',
        '课堂口径与项目现状的差异：融合与重排在 langchain-milvus 里互斥。',
        [('red', '常见误解 · 先融合再精排', [
            '以为先用 RRFRanker 融合两路分数',
            '再挂 gte-rerank-v2 做二次精排',
            '课堂文档与旧笔记都这么写，但实际跑不通']),
         ('blue', '项目现状 · 只传 reranker', [
            'reranker 与 ranker（RRF / WeightedRanker）在 langchain-milvus 里二选一',
            '传 reranker=create_reranker(query) 就是那个 Function',
            '两路候选混在一起，由 reranker 统一打分完成融合与排序']),
         ('teal', '为什么这样也成立', [
            'RRF 只按排名融合，不看问题与文档交互',
            'cross-encoder reranker 能看 query + doc 对，判得更准',
            '少一层融合流程，链路更短'])],
        '面试时先说清「二选一」，再说为什么这样设计——别背旧文档。',
        'rerank 密钥在 deploy/milvus/user.yaml，不在客户端 .env；没配就是 401。'))

    made.append(svg('R8-漏斗设计.svg', '先捞宽再收窄：fetch_k 与 k 是两个方向',
        '召回广度、重排精度与 token 成本之间的漏斗设计。',
        [('blue', '召回层 · fetch_k=10', [
            '每一路各取 10 条候选，先保召回不漏',
            '正确答案常在 3-8 位，粗排第一名经常不是它',
            '候选池里没有正确答案，reranker 再准也救不回来']),
         ('purple', '排序层 · gte-rerank-v2', [
            'cross-encoder 逐条看 query + doc 交互打分',
            '把「真正在回答」的顶上来',
            '由 Milvus 服务端外调 DashScope，不在 Python 里跑']),
         ('teal', '生成层 · k=3~5', [
            '只留 3-5 个子块给模型，控噪音与 token',
            'fetch_k 必须大于 k，否则重排没有候选池',
            '两段是耦合设计：要重排才多召回，重排贵才不能无限召回'])],
        '召回率与精确率天然对立，漏斗是工程上的折中。',
        '对外口径：双路各 10 → reranker 打分 → 留 3~5 给模型。'))

    made.append(svg('R9-效果评估.svg', '没有标注集，就没有调优基线',
        '检索效果的四个指标、当前空白与最小可行方案。',
        [('blue', '四个指标各看什么', [
            'Hit Rate@k：前 k 条里有没有正确答案',
            'Recall@k：覆盖了多少标注相关条款',
            'MRR：第一个正确答案排得多靠前',
            'NDCG@k：考虑位置与分级相关性']),
         ('amber', '单条 query 的陷阱', [
            '一个问题通常只有一个正确条款',
            '此时 Recall@k 退化成 0/1，等价于 Hit Rate@k',
            '只有一题标注多条相关时，Recall 才是比例']),
         ('teal', '现状与最小可行方案', [
            '现状：两个数字都没有，靠人工抽查几条判断',
            '10 份条款挑 30-50 题，标注 section_path（半天）',
            '脚本遍历 retrieve 比对，输出 Hit Rate@3/@5 与 MRR'])],
        '没有基线，任何参数改动都无法判断是变好还是变坏。',
        '算例：40 题命中 30 → Hit Rate@5=0.75；MRR≈0.64。'))

    made.append(svg('R10-表格解析与Markdown优化.svg', '条款是法律文本，一个字都不能改',
        'MinerU 解析的必要性，以及 Markdown 优化四条约束各防什么坑。',
        [('red', '为什么不用 pypdf', [
            '保险条款核心是表格：责任-保额对照、费率矩阵、现金价值表',
            'pypdf 按文本流抽，行列关系全丢',
            '「1. 一般医疗 300 万 2. 重疾医疗 600 万」混成字符串']),
         ('purple', 'MinerU 做什么', [
            '版面分析识别表格 / 标题 / 段落 / 页眉页脚',
            '输出保留结构的 Markdown，扫描件有 OCR 兜底',
            'Precision 模式，单文件超时 300 秒']),
         ('teal', '优化提示词四条约束', [
            '标题从一级开始 → 防切分器认不出上级',
            '目录与文档名不计入 → 防切出一堆垃圾父块',
            '只输出正文 → 防「以下是整理结果」污染首块',
            '不要修改条款 → 合规底线'])],
        '结构优化是手段，不改原文是边界——两者不能让步。',
        '没有 # 标记，整篇 5 万字会被当成一个父块，切分直接失效。'))

    made.append(svg('R11-试算收产品名.svg', '能不让模型猜 ID，就不要让它猜',
        '试算工具从收 product_id 改成收 product_name 的真实事故与代价。',
        [('red', '事故现场', [
            '用户问「达尔文12号，30岁女性，一年交多少」',
            '模型直接传 product_id=12——那是学平险，不是重疾险',
            '工具算出 240 元，模型当成达尔文12号保费报给用户']),
         ('amber', '为什么初版没拦住', [
            '旧签名收 product_id，工具只校验「ID 存不存在」',
            '12 存在，校验通过',
            '存在性校验挡不住语义错配，结果还看起来完全正常']),
         ('teal', '改成收名称', [
            '工具内 ILIKE 匹配：唯一命中才算，多命中返回候选',
            '零命中引导先查候选产品',
            '实测：达尔文12号 → id=2 → 500 元，错配消失'])],
        '让模型传名称、工具解析 ID——错误从「合理错答案」变成可拦截。',
        '代价：名称歧义多一轮确认，ILIKE 全表匹配量大后要加索引。'))

    # ---------- 工程细节篇 E1-E9 ----------
    made.append(svg('E1-interrupt人工确认.svg', '写方案前先停一下，把决定权交回用户',
        'save_insurance_plan 内 interrupt 的机制与恢复路径。',
        [('blue', '为什么要暂停', [
            '方案落库有业务影响，不能只凭模型判断',
            '工具内 interrupt({...}) 把方案草稿交用户确认',
            'interrupt 是写回 State 不合并 messages 的例外']),
         ('purple', '恢复路径', [
            '接口带 decision，Command(resume=decision) 继续',
            'ChatRequest 有 thread_id / message / decision 三字段',
            'approve 才真正落库，reject 走 cancelled 分支']),
         ('amber', '历史也要能看到中断', [
            '先查 snapshot.interrupts',
            '否则遍历 snapshot.tasks 取 task.interrupts',
            '响应带 interrupt，防用户没处理完就终止对话'])],
        '人工确认不是流程装饰，是写权益前的最后一道闸。',
        '恢复时节点从头重跑，所以副作用必须幂等。'))

    made.append(svg('E2-SSE流式.svg', 'v3 拿不到子图消息，就别用官方 messages 投影',
        'astream_events v3 的限制与自定义事件分派方案。',
        [('red', '限制现场', [
            'stream.messages 只能处理父图消息流',
            '子图的 LLM 增量与工具事件冒泡但不在默认投影里',
            '两个独立 async for 等于两个事件循环，第二个拿不到数据']),
         ('purple', '两种方案', [
            '方案一：aiostream 的 astream.merge 合并 messages 与 subgraphs',
            '方案二（项目采用）：不用官方投影，按 event["method"] 分派',
            '主图与子图事件统一处理，message-start 记 final_message_id']),
         ('teal', '四类 SSE 事件', [
            'message 文本增量 → 打字机效果',
            'additional_info 引用来源 → 可点击标记',
            'interrupt 待确认方案 / done 结束标识',
            '子图事件带 params.namespace 冒泡到父图'])],
        '事件驱动的关键是一个循环里统一分派，不是接两根管子。',
        '前端必须用 localhost，127.0.0.1 连不上——这是实际踩过的坑。'))

    made.append(svg('E3-引用溯源.svg', '引用是合规要求，不是显示效果',
        'ref-001 编号、custom 事件传递与刷新丢失的原因和修法。',
        [('blue', '编号与传递', [
            '召回父块从 1 编号：ref-001 / ref-002 ...',
            'sources 存 product_id / clause_name / section_path / content',
            'get_stream_writer 写 additional_info custom 事件']),
         ('amber', '为什么不进 messages', [
            '引用原文不适合进历史消息，会影响记忆',
            'LLM 自然语言回复也不会把原文带回去',
            'custom 事件只负责实时传输，不自动进 Graph State']),
         ('teal', '刷新丢失与修法', [
            '快照里查不到 additional_info，刷新后引用就没了',
            '流结束后 aupdate_state 写 {final_message_id: sources}',
            'State 里 additional_info 用 reducer 按消息 id 合并，get_history 再回填'])],
        '每条结论可追溯到条款原文，这是保险场景的合规底线。',
        '引用片段不写历史 messages，但必须按消息 id 落 State，否则刷新即丢。'))

    made.append(svg('E4-异常与降级.svg', '降级的目标是让用户知道发生了什么',
        '意图识别、条款检索、闲聊超限三类异常的处理策略。',
        [('blue', '意图识别', [
            '结构化输出返回 None（DeepSeek 偶发不调用）→ 重试一次',
            'except Exception 记 error 日志',
            '返回 RouteResult(intent="fallback") 走兜底节点']),
         ('purple', '条款检索', [
            '无召回时工具返回「没有查询到相关保险条款」',
            '提示词要求如实告知，不要编造',
            '宁可说没查到，也不能给一个无出处的答案']),
         ('teal', '闲聊与寒暄', [
            '寒暄正则前置命中直接回固定文案，省一次模型调用',
            '闲聊 3 轮封顶回固定话术，不再消耗调用',
            '两处规则共用 social.py，避免路由与子图判断错位'])],
        '降级的共同点：不猜、不编、不静默失败。',
        '模型超时 / 限流重试、澄清反问话术细节文档未展开。'))

    made.append(svg('E5-单事务出单.svg', '一次确认对应一次原子提交',
        '单事务出单与版本乐观锁的原因、步骤和代价。',
        [('red', '逐项改的两个问题', [
            '3 成功 1 失败会留下半成品，用户说不清保了哪些',
            '用户确认的是 v4，执行时方案已被改成 v5',
            '逐项 PATCH 没有版本概念，等于授权 A 却发生 B']),
         ('teal', '单事务六步', [
            '归属校验 → expected_version 比对 → 逐项建保单',
            '已投保 / 已下架记 skipped，其余建保单并标记 item',
            '无新建则报错；重算方案状态；任一步异常整体回滚']),
         ('amber', '代价要讲清', [
            '一项失败全单不出，比部分成功更保守',
            '版本冲突要重新确认，体验上有挫败感',
            'skipped 必须如实告知，否则用户以为全保上了'])],
        '同一 PG 实例同一 session，单事务就是最强保证。',
        'expected_version 来自 confirm 前的 pending_enroll 快照，不是实时查库。'))

    made.append(svg('E6-状态从数据库重建.svg', 'State 里的阶段只是快照，数据库才是真相',
        'reconcile_stage 为什么必须做，以及它防的两类失效。',
        [('blue', '为什么不能信 State', [
            '用户可能在页面直接改方案或投保，Agent 感知不到',
            'Checkpointer 存的是执行到某步的状态，不是库里最新值',
            '跨进程、跨会话的操作都不会反映到当前 State']),
         ('purple', 'load_plan 一进来就对账', [
            '跑 stage.py 的 reconcile_stage',
            '用 insurance_plans.status 覆盖 State 的 enrollment_stage',
            '按对账后的阶段分流到 cancelled / already_enrolled / issue']),
         ('teal', '与守卫的关系', [
            'router 守卫读 State 快照，轻量无 I/O',
            'load_plan 对账查库，防快照过期与越权',
            '两道门不是重复，是不同深度的校验'])],
        '把数据库当唯一真相，State 只当执行上下文。',
        '越权也在这里挡：归属校验失败与不存在同样返回 404。'))

    made.append(svg('E7-rerank密钥排查.svg', '401 不是代码问题，是密钥放错了地方',
        'gte-rerank-v2 的调用位置与配置归属，一类真实异常排查。',
        [('blue', '调用链路', [
            'gte-rerank-v2 是阿里云 DashScope 的 rerank 模型',
            '由 Milvus 服务端发起外部调用，不在 Python 进程里跑',
            'Milvus FunctionType.RERANK 挂自定义函数']),
         ('red', '典型失效', [
            '报错 401 Missing DashScope API Key',
            '客户端 .env 配了 DEEPSEEK_API_KEY 也没用',
            '密钥应该配在 deploy/milvus/user.yaml']),
         ('teal', '排查顺序', [
            '先看错误码来源：是 Python 抛的还是 Milvus 返回的',
            '再看调用方：客户端还是向量库服务端',
            '最后确认密钥落在对应服务的配置里'])],
        '分布式系统里，配置要跟着调用方走，不是跟着代码仓库走。',
        '同类问题：embedding 入库与检索模型不一致，也要按调用方查。'))

    made.append(svg('E8-入库幂等.svg', '先删后写：同一产品重复触发也只留一份',
        '双库幂等与一致性保障，以及单产品失败的处理。',
        [('blue', '为什么要幂等', [
            '条款改版直接重跑，同一产品可能被重复处理',
            '新旧条款混杂召回是合规风险',
            '不能靠「记得删旧数据」这种人工纪律']),
         ('purple', '双库各自保障', [
            'Milvus：expr="product_id == X" 删除后 add_documents',
            'PostgreSQL：同一 Session 同一事务内 delete_by_product_id + add_all',
            '事务保证删写要么全成、要么全回滚']),
         ('teal', '批量与失败', [
            '每个产品独立执行，单产品异常不中断批量',
            '失败清单单独补跑，重跑仍是完整替换',
            '接口异步受理返回任务 ID，支持查进度与失败明细'])],
        '幂等不是「多做几次没影响」，是「先清干净再写」。',
        'PostgreSQL 侧事务是关键：删一半留一半会产生脏数据。'))

    made.append(svg('E9-性能五层.svg', '调优先看改的是哪个指标',
        '五个发力点各自影响什么，哪些真的改检索指标。',
        [('teal', '改检索指标的三层', [
            'Query 层：模型重写为条款用语 → 影响召回率',
            '召回层：双路 + product_id + fetch_k=10 → 影响召回率',
            '排序层：gte-rerank-v2 + parent_id 去重 → 影响精确率']),
         ('amber', '不改检索指标的两层', [
            '生成层：提示词约束「基于检索结果」→ 影响答案正确性',
            '工程层：异步 / 日志 → 影响稳定性与延迟',
            '把答案错归咎于检索，是常见误判']),
         ('purple', '待补项', [
            'Query：查询扩展 / HyDE',
            '召回：换更强 embedding',
            '排序：分数阈值截断；工程：高频缓存、两库一致性校验'])],
        '先分清改的是召回率、精确率还是答案正确性，再谈优化。',
        '没有评估基线时，任何参数改动都无法判断好坏。'))

    return made


if __name__ == '__main__':
    files = build()
    print(f'✓ 生成 {len(files)} 张 SVG')
    for f in files:
        print('  ', f)
