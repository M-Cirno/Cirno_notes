#!/usr/bin/env python3
"""RAG 篇 11 张配图：每题按回答内容用不同编排。

结构映射：
1 RAG 全链路      → 五步泳道（父图 / 子图 / 检索）
2 离线入库        → 四步流水线 + 双库分叉
3 混合检索与切分  → 四个并排主题块
4 子块映射父块    → 四步顺序流 + 顺序强调
5 为什么父子块    → 左右对比 + 中间合并
6 嵌入与字段      → 双列（字段 / 口径）
7 RRF vs reranker → 误解 vs 现状对照 + 配置坑
8 漏斗设计        → 三层收窄梯形
9 效果评估        → 四指标表格 + 算例
10 PDF 与 Markdown → 三列（问题/工具/四约束）
11 试算收产品名   → 事故时间线 + 修复前后

风格：A 版（笔记规范 §6）；断言防止文字越框。
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).parent
e = escape

P = {
    'teal': ('#E1F5EE', '#0F6E56', '#04342C'),
    'blue': ('#E6F1FB', '#185FA5', '#0C447C'),
    'amber': ('#FAEEDA', '#854F0B', '#412402'),
    'red': ('#FCEBEB', '#A32D2D', '#501313'),
    'purple': ('#EEEDFE', '#534AB7', '#26215C'),
    'gray': ('#F1EFE8', '#5F5E5A', '#2C2C2A'),
}


def head(title, desc):
    return [
        '<svg viewBox="0 0 680 420" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">',
        f'<title>{e(title)}</title>', f'<desc>{e(desc)}</desc>',
        '<style>text { font-family: "Microsoft YaHei", "PingFang SC", "Segoe UI", sans-serif; }</style>',
        '<defs><marker id="ar" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M2 1L8 5L2 9" fill="none" stroke="#534AB7" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker>',
        '<marker id="ar2" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '<path d="M2 1L8 5L2 9" fill="none" stroke="#0F6E56" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></marker>',
        '</defs>',
        '<rect x="0" y="0" width="680" height="420" rx="12" fill="#F1EFE8"/>',
        f'<text x="40" y="28" font-size="13" font-weight="500" fill="#26215C">{e(title)}</text>',
    ]


def tail(conclusion, evidence):
    return [
        '<path d="M40 326L640 326" fill="none" stroke="#B4B2A9" stroke-width="0.5" stroke-dasharray="3 3"/>',
        f'<text x="40" y="352" font-size="11" font-weight="500" fill="#26215C">{e(conclusion)}</text>',
        f'<text x="40" y="376" font-size="9" fill="#5F5E5A">{e(evidence)}</text>',
        '</svg>',
    ]


def box(x, y, w, h, color, title, lines=(), size=11):
    fill, stroke, text = P[color]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
           f'<text x="{x+14}" y="{y+20}" font-size="{size}" font-weight="500" fill="{text}">{e(title)}</text>']
    for i, line in enumerate(lines):
        ly = y + 38 + i * 16
        assert ly <= y + h - 4, f'文字越框: {title} line{i} y={ly} h={h}'
        c = '#5F5E5A' if line.startswith('·') else text
        t = line[1:] if line.startswith('·') else line
        out.append(f'<text x="{x+14}" y="{ly}" font-size="9" fill="{c}">{e(t)}</text>')
    return out


def txt(x, y, content, color='#2C2C2A', size=9, anchor='start'):
    return [f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{e(content)}</text>']


def arrow(x1, y1, x2, y2, label='', marker='ar', color='#534AB7'):
    out = [f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="1.5" marker-end="url(#{marker})"/>']
    if label:
        out += txt((x1+x2)/2, y1-8, label, color, 9, 'middle')
    return out


def save(name, s):
    (OUT / name).write_text('\n'.join(s) + '\n', encoding='utf-8')
    return name


# 1. 三段纵向泳道（每段 600 宽，避免横向溢出）
def r1():
    s = head('Agentic RAG：检索权在子图，不在父图', '五个步骤按执行方分三段：父图路由、子图决策、检索与回流。')
    s += box(40, 48, 600, 78, 'blue', '父图 · 第一步 · 只做分流', [
        'HumanMessage 写入 messages → route 拼上下文：上轮工作流 + 上轮 AI 回复 + 本轮提问',
        'with_structured_output(RouteResult) 识别意图 → Command(goto="recommendation_plan")，父图不碰检索'])
    s += arrow(340, 126, 340, 142, '')
    s += box(40, 150, 600, 78, 'purple', '子图 · 第二步 · 自主决策', [
        'create_agent + 3 个工具：画像不全只追问 / 信息完备查候选产品 / 问条款调 query_product_clause',
        '方案生成后 interrupt 交用户确认，approve 后走 Command(resume=decision) 继续落库'])
    s += arrow(340, 228, 340, 244, '')
    s += box(40, 252, 600, 66, 'teal', '检索与回流 · 三到五步', [
        'retrieve 四层：双路召回 → reranker 打分 → product_id 过滤 → parent_id 回查父块',
        '拼成「章节路径 + 条款内容」；每个事实后跟 [ref-001]；SSE 推流，引用按消息 id 回写 State'])
    s += tail('固定流程 RAG 会做无效检索；把检索权交给模型才贴近真人顾问。',
              '项目现状：工具从三个扩到四个，新增 calculate_premium 且收产品名。')
    return save('R1-RAG全链路.svg', s)


# 2. 四步流水线 + 双库分叉
def r2():
    s = head('入库流水线：每一步都在补上一步的缺陷', '解析 → 优化 → 切分 → 双库存储，整条链路按 product_id 幂等。')
    steps = [(40, '第一步 · 解析', 'MinerU Precision', '不用 pypdf：表格行列全丢'),
             (190, '第二步 · 优化', '大模型重排标题', '提示词：不要修改保险条款'),
             (340, '第三步 · 切分', '父块按标题 / 子块递归', '500 字 / 50 重叠 / 路径前缀')]
    for x, t, l1, l2 in steps:
        s += box(x, 52, 140, 96, 'blue', t, [l1, l2], size=10)
    s += arrow(180, 100, 190, 100, '')
    s += arrow(330, 100, 340, 100, '')
    s += box(500, 52, 140, 96, 'purple', '第四步 · 双库', [
        '子块 → Milvus', '父块 → PostgreSQL', 'parent_id 强关联'], size=10)
    s += arrow(480, 100, 500, 100, '')
    s += box(40, 168, 290, 68, 'teal', 'Milvus 侧幂等', [
        'expr="product_id == X" 删旧',
        '再 add_documents 写新子块'])
    s += box(350, 168, 290, 68, 'amber', 'PostgreSQL 侧幂等', [
        '同一 Session 同一事务内',
        'delete_by_product_id + add_all'])
    s += box(40, 252, 600, 62, 'gray', '失败与批量', [
        '单产品异常记录后继续，不整批中断；失败清单单独补跑',
        '跑完看 failed 清单——MinerU 单文件默认超时 300 秒'])
    s += tail('解析丢结构 → 优化补标题 → 切分拆粒度 → 双库各存所长。',
              '接口异步受理返回任务 ID，Java 后台保存产品后回调增量入库。')
    return save('R2-离线入库流水线.svg', s)


# 3. 四个并排主题块
def r3():
    s = head('四个设计各自解决一个问题', '加载、切分、父子块、混合检索不是一件事，别混着答。')
    blocks = [
        (40, 'blue', '加载', ['复杂 PDF 多表格', 'MinerU 转 Markdown', '模型只修标题不改条款']),
        (190, 'purple', '切分', ['父块按标题结构切', '子块 500 字 / 50 重叠', '章节路径做前缀']),
        (340, 'teal', '父子块', ['子块找得准', '父块给得全', '靠 parent_id 回挂']),
        (490, 'amber', '混合检索', ['dense 语义 + sparse BM25', 'reranker 统一打分', 'product_id 限定产品']),
    ]
    for x, c, t, ls in blocks:
        s += box(x, 56, 140, 140, c, t, ls, size=11)
    s += box(40, 212, 600, 96, 'gray', '两个容易被追问的点', [
        '为什么父块不也进向量库？——重复向量影响精度，也增加存储压力',
        '为什么两路检索？——「肝炎」与条款「既往症」字面无关，只有语义能命中',
        '子块不只决定能否命中，还决定谁排前面——它带章节路径前缀'])
    s += tail('每个设计有明确职责，面试时按块讲，不要笼统一句「做了 RAG」。',
              '课堂口径：RRF 融合 + rerank 二选一，详见第 7 题。')
    return save('R3-混合检索与重排.svg', s)


# 4. 四步顺序流 + 顺序强调
def r4():
    s = head('子块回挂父块：顺序就是相关性', '四步顺序流，任何一步打乱顺序都会丢掉检索的排序信息。')
    steps = [
        (40, '① 取 parent_id', '从每个子块 metadata 取', 'dict.fromkeys 保序去重'),
        (190, '② 批量回查', 'parent_ids 调 list_by_ids', '一次批量，不是逐条查'),
        (340, '③ 建映射表', '{str(parent.id): parent}', '用字符串 id 做 key'),
        (490, '④ 按序组装', '遍历 parent_ids 取映射', 'DB 不保序，必须手动重排'),
    ]
    for x, t, l1, l2 in steps:
        s += box(x, 64, 140, 104, 'blue' if x < 340 else 'purple', t, [l1, l2], size=10)
    for x in [180, 330, 480]:
        s += arrow(x, 116, x+10, 116, '')
    s += box(40, 190, 290, 84, 'amber', '为什么必须重排', [
        '向量检索和 reranker 的结果有相关性顺序',
        'list_by_ids 返回顺序不保证'])
    s += box(350, 190, 290, 84, 'teal', '父块带回什么', [
        'section_path / clause_name / content',
        '既给 LLM 当上下文，也供前端展示来源'])
    s += box(40, 288, 600, 30, 'gray', '', [])
    s += txt(54, 306, '查不到召回就返回空列表；去重保序靠 dict 而不是 set', '#2C2C2A')
    s += tail('回挂父块不是附加信息，是把「命中」变成「可用答案」。',
              '关键：DB 查询不保序，按 parent_ids 的召回顺序遍历映射表。')
    return save('R4-子块映射父块.svg', s)


# 5. 左右对比 + 中间合并
def r5():
    s = head('大块完整但糊，小块精准但碎', '两种单级切法各有缺陷，父子块把两个目标拆开。')
    s += box(40, 56, 270, 120, 'red', '单级大块', [
        '「责任免除」整节当一个 chunk',
        '语义完整但噪音大',
        '语义被稀释，检索精度低',
        '召回的是「一整章」，模型自己找答案'])
    s += box(370, 56, 270, 120, 'amber', '单级小块', [
        '递归切成小片段',
        '语义纯、检索精准',
        '但单看子块可能缺上下文',
        '用户拿到片段，看不出是哪一款哪一项'])
    s += arrow(310, 116, 368, 116, '')
    s += box(40, 196, 600, 112, 'teal', '父子块 · 两个目标拆开', [
        '小的子块进向量库负责「找得准」；大的父块进数据库负责「给得全」',
        '召回子块后回挂父块补上下文——检索单元与生成单元分离',
        '子块带章节路径前缀，是多对一语义投影，不是父块的纯切片',
        '备选方案：向量库同时存父块字段 → 重复向量影响精度也增加存储，没采用'])
    s += tail('块大精度低、块小上下文缺——父子块是工程折中，不是银弹。',
              '父块按标题结构感知切，子块定长递归切——两者算法不同。')
    return save('R5-父子块切分理由.svg', s)


# 6. 双列：字段 / 口径
def r6():
    s = head('字段设计与嵌入口径是两回事', '左列讲 schema 怎么定，右列讲实际用的是哪个模型——后者口径不一致。')
    s += box(40, 52, 290, 200, 'blue', '字段设计', [
        '子块：id / parent_id / content / product_id',
        'Milvus：text / pk / dense / sparse',
        '另有 product_id / parent_id 标量字段',
        'vector_field=[dense, sparse]',
        '稠密与稀疏由 LangChain 生成',
        '内置 BM25 函数做稀疏检索'])
    s += box(350, 52, 290, 200, 'amber', '嵌入口径（不一致）', [
        '入库脚本 / Notebook：',
        '  Ollama qwen3-embedding:0.6b',
        '  dimensions=1024',
        'app.rag 模块：',
        '  DashScope text-embedding-v4',
        '  没写维度参数'])
    s += box(40, 268, 600, 48, 'gray', '稠密检索做什么', [
        '文本映射成向量按相似度找最近邻：「肝炎」能匹配「既往症」，但编号金额弱于 BM25'])
    s += tail('同一套库内入库与检索必须用同一模型，否则向量空间不一致。',
              '面试时说明两处口径差异比掩盖更可信——这是真实项目的常态。')
    return save('R6-嵌入与向量字段.svg', s)


# 7. 误解 vs 现状对照
def r7():
    s = head('RRF 和 reranker 是二选一，不是两步', '课堂口径与代码现状有出入，说清楚反而加分。')
    s += box(40, 52, 290, 128, 'red', '常见误解 · 先融合再精排', [
        '先用 RRFRanker 融合两路分数',
        '再挂 gte-rerank-v2 二次精排',
        '课堂文档和旧笔记都这么写',
        '但在 langchain-milvus 里跑不通'])
    s += box(350, 52, 290, 128, 'teal', '项目现状 · 只传 reranker', [
        'reranker 与 ranker（RRF / Weighted）二选一',
        '传 reranker=create_reranker(query)',
        '两路候选混在一起统一打分',
        '融合与排序由 reranker 一次完成'])
    s += box(40, 196, 600, 112, 'amber', '为什么这样也成立 + 配套坑', [
        'RRF 只按排名融合，不看问题与文档的交互',
        'cross-encoder reranker 能看 query + doc 对，判得更准，链路也更短',
        '坑：rerank 由 Milvus 服务端外调 DashScope，不在 Python 进程里跑',
        '密钥在 deploy/milvus/user.yaml，不是客户端 .env；没配就是 401'])
    s += tail('先说清「二选一」这个事实，再说为什么这样设计。',
              '别背旧文档口径——面试官问细节时会对不上代码。')
    return save('R7-RRF与reranker.svg', s)


# 8. 三层收窄 + 左侧数量刻度（说明移出框体）
def r8():
    s = head('先捞宽再收窄：fetch_k 与 k 是两个方向', '三层漏斗：召回保不漏，重排提精度，生成控噪音。')
    # 左侧刻度
    s += txt(40, 82, '20 条', '#185FA5', 10)
    s += txt(40, 172, '20 条', '#534AB7', 10)
    s += txt(40, 268, '3~5 条', '#0F6E56', 10)
    s += box(110, 52, 530, 76, 'blue', '召回层 · fetch_k=10', [
        'dense 与 sparse 每一路各取 10 条候选，先保召回不漏',
        '正确答案常在 3-8 位——粗排第一名经常不是它',
        '候选池里没有正确答案，reranker 再准也救不回来'])
    s += arrow(375, 128, 375, 144, '')
    s += box(150, 152, 450, 76, 'purple', '排序层 · gte-rerank-v2', [
        'cross-encoder 逐条看 query + doc 交互打分',
        '把「真正在回答」的顶上来，不只看排名',
        'Milvus 服务端外调 DashScope，不在 Python 里跑'])
    s += arrow(375, 228, 375, 244, '')
    s += box(210, 252, 330, 60, 'teal', '生成层 · k=3~5', [
        '只留 3-5 个子块给模型',
        '控噪音与 token'])
    s += tail('召回率与精确率天然对立，漏斗是工程折中。',
              'fetch_k 必须大于 k：要重排才多召回，重排贵才不能无限召回；口径：双路各 10 → 打分 → 留 3~5。')
    return save('R8-漏斗设计.svg', s)


# 9. 四指标表格 + 算例
def r9():
    s = head('没有标注集，就没有调优基线', '四个指标各看一面；单题 Recall 会退化成 0/1。')
    s += box(40, 52, 600, 104, 'blue', '四个指标', [
        'Hit Rate@k：前 k 条里有没有正确答案    → 命中题数 / 总题数',
        'Recall@k：覆盖了多少相关条款        → 命中数 / 标注相关总数',
        'MRR：第一个正确答案排得多靠前      → 平均(1 / 首次命中排名)',
        'NDCG@k：考虑位置与分级相关性      → 折损累计增益 / 理想增益'])
    s += box(40, 170, 290, 76, 'amber', '单条 query 的陷阱', [
        '一个问题通常只有一个正确条款',
        '此时 Recall@k 退化成 0/1，等价于 Hit Rate'])
    s += box(350, 170, 290, 76, 'teal', '算例（40 题 top-5）', [
        '命中 30 题 → Hit Rate@5 = 0.75',
        '第1名22题/第2名5题/第3名3题 → MRR≈0.64'])
    s += box(40, 262, 600, 54, 'gray', '现状与最小可行方案', [
        '现状：没标注集没脚本，靠人工抽查；方案：挑 30-50 题标注 section_path，脚本跑 retrieve 比对'])
    s += tail('没有基线，任何参数改动都无法判断是变好还是变坏。',
              '五个着力点只有 Query / 召回 / 排序这三层改检索指标。')
    return save('R9-效果评估.svg', s)


# 10. 三列：问题 / 工具 / 四约束
def r10():
    s = head('条款是法律文本，一个字都不能改', '为什么用 MinerU、为什么还要模型优化、四条约束各防什么。')
    s += box(40, 52, 180, 130, 'red', '问题 · pypdf 不行', [
        '条款核心是表格',
        '责任-保额对照表',
        '费率矩阵 / 现金价值表',
        '按文本流抽 → 行列关系全丢'])
    s += box(238, 52, 180, 130, 'blue', '工具 · MinerU', [
        'Precision 模式解析',
        '版面分析识别表格标题',
        '输出保留结构的 Markdown',
        '扫描件有 OCR 兜底'])
    s += box(436, 52, 204, 130, 'purple', '为什么还要大模型优化', [
        '没有 # 标记',
        '整篇 5 万字被当一个父块',
        '切分失效，召回「一整章」',
        '只修标题层级，不改条款'])
    s += box(40, 200, 600, 108, 'amber', '提示词四条约束 · 各防一个坑', [
        '标题从一级开始 → 防切分器认不出上级，section_path 残缺',
        '目录与文档名不计入 → 防切出一堆「第 X 页」垃圾父块',
        '只输出正文 → 防「以下是整理结果：」污染第一个父块',
        '不要修改条款 → 合规底线，条款是法律文本'])
    s += tail('结构优化是手段，不改原文是边界——两者不能让步。',
              'MinerU 单文件超时 300 秒，单产品失败记录后继续。')
    return save('R10-表格解析与Markdown优化.svg', s)


# 11. 事故时间线 + 修复前后
def r11():
    s = head('能不让模型猜 ID，就不要让它猜', '一次真实事故：合理错答案比报错更危险。')
    s += box(40, 52, 600, 92, 'red', '事故现场', [
        '用户问「达尔文12号，30岁女性，一年交多少」',
        '模型直接传 product_id=12 —— 那是学平险，不是重疾险',
        '工具算出 240 元，模型当成达尔文12号保费报给用户'])
    s += box(40, 156, 290, 76, 'amber', '为什么初版没拦住', [
        '旧签名收 product_id',
        '工具只校验「ID 存不存在」，12 存在 → 通过'])
    s += box(350, 156, 290, 76, 'teal', '改成收名称', [
        'product_name + ILIKE 匹配',
        '唯一命中才算；多命中返回候选；零命中引导查产品'])
    s += box(40, 248, 600, 68, 'gray', '验证与代价', [
        '实测：达尔文12号 → id=2 → 年缴 500 元，错配消失',
        '代价：名称歧义多一轮确认；ILIKE 全表匹配量大后要加索引'])
    s += tail('错误从「合理错答案」变成可拦截——把语义判断收回代码。',
              '已知缺口：query_product_clause 仍收裸 int，不校验存在性。')
    return save('R11-试算收产品名.svg', s)


if __name__ == '__main__':
    made = [r1(), r2(), r3(), r4(), r5(), r6(), r7(), r8(), r9(), r10(), r11()]
    print(f'✓ 重画 {len(made)} 张')
    for m in made:
        print('  ', m)
