#!/usr/bin/env python3
"""工程细节篇 9 张配图：每题按回答内容用不同编排。

1 interrupt      → 横向时间线 + 确认分支
2 SSE            → 单循环分派 → 四类事件 → 前端动作
3 引用溯源       → 实时路径 / 持久路径双轨
4 异常降级       → 2×2 故障矩阵
5 单事务出单     → 问题对比 + 六步事务条
6 状态重建       → 快照 vs 数据库 对账
7 rerank 401     → 三步排查阶梯
8 入库幂等       → 双库并行删写
9 性能五层       → 五层分层表（标注是否改检索指标）

风格：A 版（笔记规范 §6）；box() 内断言防越框。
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


WARN = []


def box(x, y, w, h, color, title, lines=(), size=11):
    fill, stroke, text = P[color]
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
           f'<text x="{x+14}" y="{y+20}" font-size="{size}" font-weight="500" fill="{text}">{e(title)}</text>']
    for i, line in enumerate(lines):
        ly = y + 38 + i * 16
        if ly > y + h - 4:
            WARN.append(f'越框: {title} line{i} y={ly} 需要 h>={42 + i * 16}')
        c = '#5F5E5A' if line.startswith('·') else text
        t = line[1:] if line.startswith('·') else line
        out.append(f'<text x="{x+14}" y="{ly}" font-size="9" fill="{c}">{e(t)}</text>')
    return out


def band(x, y, w, h, color, content, size=9):
    fill, stroke, text = P[color]
    return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
            f'<text x="{x+14}" y="{y + h/2 + size*0.36:.0f}" font-size="{size}" fill="{text}">{e(content)}</text>']


def txt(x, y, content, color='#2C2C2A', size=9, anchor='start'):
    return [f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{e(content)}</text>']


def arrow(x1, y1, x2, y2, marker='ar', color='#534AB7'):
    return [f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="1.5" marker-end="url(#{marker})"/>']


def save(name, s):
    (OUT / name).write_text('\n'.join(s) + '\n', encoding='utf-8')
    return name


# 1. 横向时间线 + 确认分支
def e1():
    s = head('写方案前先停一下，把决定权交回用户', 'interrupt 只是暂停；恢复时节点从头重跑，不是断点续。')
    # 时间线节点
    nodes = [(40, '用户提问'), (170, '方案生成'), (300, 'interrupt'), (430, '用户确认'), (560, 'resume')]
    for x, t in nodes:
        c = 'amber' if t == 'interrupt' else ('teal' if t == 'resume' else 'blue')
        fill, stroke, text = P[c]
        s.append(f'<rect x="{x}" y="58" width="86" height="40" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
        s.append(f'<text x="{x+43}" y="83" font-size="10" fill="{text}" text-anchor="middle">{e(t)}</text>')
    for x in [126, 256, 386, 516]:
        s += arrow(x, 78, x+14, 78)
    # 分支
    s += arrow(343, 98, 343, 124)
    s.append('<text x="200" y="114" font-size="9" fill="#0F6E56">approve</text>')
    s.append('<path d="M300 98L185 98L185 126" fill="none" stroke="#0F6E56" stroke-width="1.5" marker-end="url(#ar2)"/>')
    s.append('<path d="M386 98L495 98L495 126" fill="none" stroke="#A32D2D" stroke-width="1.5" marker-end="url(#ar)"/>')
    s.append('<text x="506" y="114" font-size="9" fill="#A32D2D">reject</text>')
    s += box(60, 128, 250, 60, 'teal', 'Command(resume=decision)', [
        'save_insurance_plan 真正落库',
        '写回方案，返回结果'])
    s += box(370, 128, 250, 60, 'red', 'cancelled 分支', [
        '方案保留，不落库',
        '补一句取消文案'])
    s += box(40, 200, 600, 50, 'blue', '中断信息要能查出来', [
        '先看 snapshot.interrupts，否则遍历 snapshot.tasks 取 task.interrupts'])
    s += box(40, 258, 600, 58, 'amber', '重放语义 · 最容易答错的一点', [
        '恢复不是从断点继续，是从该节点开头重跑；已执行过的副作用会再执行一次',
        '所以节点里的写操作必须幂等——这是 interrupt 的代价，不是实现缺陷'])
    s += tail('人工确认不是流程装饰，是写权益前的最后一道闸。',
              'ChatRequest 三个字段：thread_id / message / decision。')
    return save('E1-interrupt人工确认.svg', s)


# 2. 单循环分派 → 四类事件
def e2():
    s = head('v3 拿不到子图消息，就别用官方 messages 投影', '一个循环按 method 分派，四类事件各推各的前端动作。')
    s += box(40, 52, 200, 120, 'purple', 'astream_events v3', [
        'async for event in stream',
        '按 event["method"] 分派',
        '主图与子图事件统一处理',
        'message-start 记 final_message_id'])
    for i, (t, c) in enumerate([('message', 'blue'), ('additional_info', 'teal'),
                                 ('interrupt', 'amber'), ('done', 'gray')]):
        y = 44 + i * 40
        fill, stroke, text = P[c]
        s.append(f'<rect x="280" y="{y}" width="150" height="32" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
        s.append(f'<text x="355" y="{y+21}" font-size="10" fill="{text}" text-anchor="middle">{e(t)}</text>')
        s.append(f'<path d="M240 {112}L258 {112}L258 {y+16}L276 {y+16}" fill="none" stroke="#534AB7" stroke-width="1.2" marker-end="url(#ar)"/>')
    acts = [('文本增量 → 打字机', 'blue'), ('引用来源 → 可点击标记', 'teal'),
            ('待确认方案 → 确认卡', 'amber'), ('[DONE] → 收尾', 'gray')]
    for i, (t, c) in enumerate(acts):
        y = 44 + i * 40
        fill, stroke, text = P[c]
        s.append(f'<rect x="470" y="{y}" width="170" height="32" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
        s.append(f'<text x="484" y="{y+21}" font-size="9" fill="{text}">{e(t)}</text>')
    s += box(40, 190, 600, 60, 'red', '为什么不用 stream.messages', [
        'v3 的 messages 投影只处理父图消息，子图的增量拿不到',
        '两个独立 async for 等于两个事件循环——第一个结束，第二个就收不到事件'])
    s += box(40, 254, 600, 58, 'gray', '另一条路：aiostream 合并', [
        'astream.merge 把 messages 与 subgraphs 合成一个循环，也能解决',
        '项目没走这条，因为自定义分派能同时处理 custom 事件，代码更集中'])
    s += tail('事件驱动的关键是一个循环里统一分派，不是接两根管子。',
              '前端必须用 localhost；用 127.0.0.1 连不上，是实际踩过的坑。')
    return save('E2-SSE流式.svg', s)


# 3. 双轨：实时路径 / 持久路径
def e3():
    s = head('引用是合规要求，不是显示效果', '实时靠 custom 事件，持久靠按消息 id 回写 State——两条轨缺一不可。')
    s += band(40, 50, 600, 34, 'teal', '实时轨：工具 get_stream_writer → custom 事件 → service → 推 SSE')
    s += band(40, 94, 600, 34, 'blue', '持久轨：流结束 aupdate_state 写 {final_message_id: sources} → get_history 回填')
    s += box(40, 146, 290, 76, 'amber', '为什么不进 messages', [
        '引用原文会污染对话记忆',
        'LLM 的自然语言回复也不会带原文回去',
        '但必须落 State，否则刷新即丢'])
    s += box(350, 146, 290, 76, 'purple', '编号与结构', [
        'ref-001 起，按召回顺序编号',
        '存 product_id / clause_name',
        'section_path / content'])
    s += box(40, 234, 600, 76, 'red', '丢失的完整因果链', [
        'custom 事件只负责实时传输，不自动进 Graph State',
        '于是历史快照里查不到 additional_info —— 刷新页面引用全没了',
        '修法不是改前端，是流结束后补一次 aupdate_state，让 State 与消息 id 对齐'])
    s += tail('每条结论可追溯到条款原文，这是保险场景的合规底线。',
              'additional_info 用 reducer 按消息 id 合并，多条消息的引用互不覆盖。')
    return save('E3-引用溯源.svg', s)


# 4. 2×2 故障矩阵
def e4():
    s = head('降级的目标是让用户知道发生了什么', '四类故障各有固定的处理动作，共同点是不猜、不编、不静默。')
    cells = [
        (40, 50, 'red', '意图识别失败', [
            '现象：structured output 返回 None',
            '处理：重试一次 → 仍失败记 error',
            '结果：RouteResult(intent="fallback")']),
        (350, 50, 'amber', '条款无召回', [
            '现象：检索结果为空',
            '处理：工具返回「没有查询到相关条款」',
            '约束：提示词禁止编造答案']),
        (40, 156, 'blue', '闲聊超限', [
            '现象：chitchat_count 达到 3',
            '处理：不再调模型，回固定话术',
            '收益：情绪输出不消耗调用']),
        (350, 156, 'teal', '寒暄命中', [
            '现象：正则命中 greeting / thanks',
            '处理：直接回固定短句，不进 LLM',
            '收益：省一次调用，也减少误判']),
    ]
    for x, y, c, t, ls in cells:
        s += box(x, y, 290, 94, c, t, ls)
    s += box(40, 266, 600, 50, 'gray', '两处规则共用一个源', [
        '寒暄正则放在 social.py，route 与 chitchat 共用——避免「路由认为是寒暄、子图认为是真问题」'])
    s += tail('四类降级的共同点：不猜、不编、不静默失败。',
              '模型超时 / 限流、工具失败重试、澄清反问话术，文档未展开。')
    return save('E4-异常与降级.svg', s)


# 5. 问题对比 + 六步事务条
def e5():
    s = head('一次确认对应一次原子提交', '逐项 PATCH 留下半成品与版本错配，单事务一次解决。')
    s += box(40, 48, 290, 84, 'red', '逐项 PATCH 的两个问题', [
        '3 成功 1 失败 → 半成品，说不清保了哪些',
        '确认的是 v4，执行时已改成 v5',
        '没有版本概念：授权 A 却发生 B'])
    s += box(350, 48, 290, 84, 'teal', '单事务的保证', [
        '全部建单成功才提交',
        '任一步异常整体回滚',
        '版本不一致直接 409'])
    # 六步横条
    steps = ['归属校验', '版本比对', '逐项建单', '标记 item', '重算状态', '提交']
    x = 40
    for i, st in enumerate(steps):
        w = 88
        fill, stroke, text = P['blue'] if i < 5 else P['teal']
        s.append(f'<rect x="{x}" y="160" width="{w}" height="38" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
        s.append(f'<text x="{x+w/2}" y="183" font-size="9" fill="{text}" text-anchor="middle">{e(st)}</text>')
        if i < 5:
            s += arrow(x+w, 179, x+w+10, 179)
        x += w + 10
    s += box(40, 216, 600, 60, 'amber', '跳过项必须如实说', [
        '已投保 / 已下架的项记 skipped，不是成功——出单摘要要分开列',
        '否则用户以为全保上了，实际只保了两项'])
    s += box(40, 286, 600, 30, 'gray', '', [])
    s += txt(54, 305, '为什么不用分布式事务：保单与方案项在同一 PG 实例、同一 session，单事务就是最强保证', '#2C2C2A')
    s += tail('单事务防半成品，版本锁防授权错配。',
              'expected_version 来自 confirm 前的 pending_enroll 快照，不是实时查库。')
    return save('E5-单事务出单.svg', s)


# 6. 快照 vs 数据库 对账
def e6():
    s = head('State 里的阶段只是快照，数据库才是真相', '两道门深度不同：router 守卫读内存，load_plan 读库对账。')
    s += box(40, 50, 250, 96, 'amber', 'State 快照（可能过期）', [
        'enrollment_stage 是上次执行时写的',
        '用户可能在页面直接改方案',
        '跨进程 / 跨会话操作都感知不到'])
    s += box(390, 50, 250, 96, 'teal', '数据库（唯一真相）', [
        'insurance_plans.status 是当前值',
        'load_plan 一进来就查',
        '归属校验也在这里做'])
    s += arrow(290, 98, 388, 98, 'ar2', '#0F6E56')
    s.append('<text x="339" y="90" font-size="9" fill="#0F6E56" text-anchor="middle">reconcile_stage</text>')
    s += band(40, 162, 600, 34, 'purple', '对账后按阶段分流：cancelled / already_enrolled / no_plan / issue —— 全看数据库，不看 State')
    s += box(40, 208, 290, 100, 'blue', '第一道门 · router 守卫', [
        '读 State 快照',
        '无 I/O，成本极低',
        '防：意图与业务状态不匹配',
        '局限：快照可能过期'])
    s += box(350, 208, 290, 100, 'teal', '第二道门 · load_plan 对账', [
        '查数据库',
        '有一次 IO',
        '防：快照过期与越权',
        '归属失败与不存在同样返回 404'])
    s += tail('把数据库当唯一真相，State 只当执行上下文。',
              '两道门不是重复校验，深度不同：一个防错配，一个防过期。')
    return save('E6-状态从数据库重建.svg', s)


# 7. 三步排查阶梯
def e7():
    s = head('401 不是代码问题，是密钥放错了地方', '三步定位：谁抛的 → 谁在调 → 配置在哪。')
    steps = [
        (40, '第一步 · 看错误来源', 'blue', [
            '是 Python 抛的异常，还是 Milvus 返回的错误码',
            '异常栈在客户端，错误码来自服务端——先分清']),
        (40, '第二步 · 看调用方', 'purple', [
            'gte-rerank-v2 由 Milvus 服务端外调 DashScope',
            'Python 进程里根本没有这个 HTTP 请求']),
        (40, '第三步 · 查对应配置', 'teal', [
            '密钥在 deploy/milvus/user.yaml',
            '客户端 .env 里配 DEEPSEEK_API_KEY 没用']),
    ]
    y = 50
    for _, t, c, ls in steps:
        s += box(40, y, 600, 66, c, t, ls)
        y += 74
    s += box(40, 272, 600, 44, 'red', '最容易走的弯路', [
        '在客户端 .env 里反复改 key、重启 Python 服务——改十次也不会生效，因为调用方不是它'])
    s += tail('分布式系统里配置跟着调用方走，不跟着代码仓库走。',
              '同类问题：embedding 入库与检索模型不一致，也要按调用方查。')
    return save('E7-rerank密钥排查.svg', s)


# 8. 双库并行删写
def e8():
    s = head('先删后写：同一产品重复触发也只留一份', '两个库各自保证原子替换，批量时单产品失败不拖累其他。')
    s += box(40, 50, 290, 118, 'purple', 'Milvus · 向量库', [
        'expr="product_id == X" 删除旧子块',
        '再 add_documents 写新版本',
        '该产品下只保留最新切块'])
    s += box(350, 50, 290, 118, 'teal', 'PostgreSQL · 父块', [
        '同一 Session、同一事务内',
        'delete_by_product_id + add_all',
        '事务保证删写全成或全回滚'])
    s.append('<text x="339" y="118" font-size="18" fill="#5F5E5A" text-anchor="middle">+</text>')
    s += box(40, 186, 600, 60, 'amber', '为什么事务是关键', [
        'PG 侧删一半、写一半会留下脏数据：新旧父块混杂，召回时拿到互相矛盾的条款',
        'Milvus 侧没有事务，靠「先删后写 + 按 product_id 隔离」保证同一产品只有一份'])
    s += box(40, 262, 600, 50, 'gray', '批量与重试', [
        '每个产品独立执行；单产品异常记录后继续，失败清单单独补跑；重跑仍是完整替换'])
    s += tail('幂等不是「多做几次没影响」，是「先清干净再写」。',
              '接口异步受理返回任务 ID，支持查进度与失败明细。')
    return save('E8-入库幂等.svg', s)


# 9. 五层分层表（标注是否改检索指标）
def e9():
    s = head('调优先看改的是哪个指标', '五层里只有三层真正改检索指标，另两层改的是答案正确性与稳定性。')
    rows = [
        ('Query 层', '召回率', 'blue', '模型重写为条款用语', '查询扩展 / HyDE'),
        ('召回层', '召回率', 'blue', '双路 + product_id + fetch_k=10', '换更强 embedding'),
        ('排序层', '精确率', 'purple', 'gte-rerank-v2 + parent_id 去重', '分数阈值截断'),
        ('生成层', '答案正确性', 'amber', '提示词约束「基于检索结果」', '引用溯源、答案自检'),
        ('工程层', '稳定性与延迟', 'gray', '异步、日志可查', '高频缓存、两库一致性'),
    ]
    s.append('<text x="54" y="60" font-size="10" font-weight="500" fill="#5F5E5A">层</text>')
    s.append('<text x="190" y="60" font-size="10" font-weight="500" fill="#5F5E5A">影响什么</text>')
    s.append('<text x="330" y="60" font-size="10" font-weight="500" fill="#5F5E5A">已做</text>')
    s.append('<text x="540" y="60" font-size="10" font-weight="500" fill="#5F5E5A">待补</text>')
    y = 70
    for name, metric, c, done, todo in rows:
        fill, stroke, text = P[c]
        s.append(f'<rect x="40" y="{y}" width="600" height="42" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>')
        s.append(f'<text x="54" y="{y+26}" font-size="10" font-weight="500" fill="{text}">{e(name)}</text>')
        s.append(f'<text x="190" y="{y+26}" font-size="9" fill="{text}">{e(metric)}</text>')
        s.append(f'<text x="330" y="{y+26}" font-size="9" fill="{text}">{e(done)}</text>')
        s.append(f'<text x="540" y="{y+26}" font-size="9" fill="{text}">{e(todo)}</text>')
        y += 50
    s += tail('先分清改的是召回率、精确率还是答案正确性，再谈优化。',
              '常见误判：答案是错的，但检索结果里根本没有那条条款——那是召回问题，不是生成问题。')
    return save('E9-性能五层.svg', s)


if __name__ == '__main__':
    made = [e1(), e2(), e3(), e4(), e5(), e6(), e7(), e8(), e9()]
    print(f'✓ 重画 {len(made)} 张')
    for m in made:
        print('  ', m)
    if WARN:
        print(f'\n⚠ {len(WARN)} 处越框:')
        for w in WARN: print('   ', w)
