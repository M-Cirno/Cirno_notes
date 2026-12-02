#!/usr/bin/env python3
"""架构篇 10 张配图：每题按回答内容用不同编排，不再套三段式模板。

统一保持 A 版风格（笔记规范 §6）：
- viewBox 0 0 680 420，米白底 #F1EFE8
- title / desc / style 三件套
- 标题 13px 紫色 #26215C；正文 9-10px；字重 400/500
- 分区整块浅色填充 + 色系描边 0.5px
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).parent
e = escape

P = {
    'teal':   ('#E1F5EE', '#0F6E56', '#04342C'),
    'blue':   ('#E6F1FB', '#185FA5', '#0C447C'),
    'amber':  ('#FAEEDA', '#854F0B', '#412402'),
    'red':    ('#FCEBEB', '#A32D2D', '#501313'),
    'purple': ('#EEEDFE', '#534AB7', '#26215C'),
    'gray':   ('#F1EFE8', '#5F5E5A', '#2C2C2A'),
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
        c = '#5F5E5A' if line.startswith('·') else text
        t = line[1:] if line.startswith('·') else line
        out.append(f'<text x="{x+14}" y="{y+38+i*16}" font-size="9" fill="{c}">{e(t)}</text>')
    return out


def arrow(x1, y1, x2, y2, label='', marker='ar', color='#534AB7'):
    out = [f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="{color}" stroke-width="1.5" marker-end="url(#{marker})"/>']
    if label:
        out.append(f'<text x="{(x1+x2)/2:.0f}" y="{y1-8}" font-size="9" fill="{color}" text-anchor="middle">{e(label)}</text>')
    return out


def save(name, lines):
    (OUT / name).write_text('\n'.join(lines) + '\n', encoding='utf-8')
    return name


# ---------- 1. 三层堆叠 + 层间箭头 ----------
def a1():
    s = head('父图只分流，子图才干活', '入口层 → 编排层 → 业务层，三层职责不越界。')
    s += box(40, 48, 600, 66, 'blue', '入口层 · route 节点', [
        '五类意图：chitchat / recommendation_plan / claim / human_handoff / fallback',
        '寒暄正则前置直接回短句；非寒暄走 with_structured_output(RouteResult)'])
    s.append('<path d="M340 114L340 132" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#ar)"/>')
    s.append('<text x="350" y="128" font-size="9" fill="#534AB7">goto=intent</text>')
    s += box(40, 140, 600, 66, 'purple', '编排层 · Command', [
        'Command(update={previous_workflow, active_workflow}, goto=intent)',
        '改状态与跳转一次完成；条件边做不到这件事'])
    s.append('<path d="M340 206L340 222" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#ar)"/>')
    s.append('<text x="350" y="218" font-size="9" fill="#534AB7">业务节点</text>')
    s += box(40, 226, 600, 90, 'teal', '业务层 · 三个能干活的分支', [
        '闲聊子图：短回复 + 3 轮封顶 + 引导回业务',
        '顾问子图：create_agent + 工具 + 方案 interrupt',
        '顾问 → post_recommendation（父图节点）：判定本轮是否真的新建了方案',
        '有方案 → enrollment（确定性子图，七节点不挂工具）；无方案 → END'])
    s += tail('职责隔离是主线：入口只有一个，业务各自独立。',
              '父图 8 节点：router / chitchat / recommendation_plan / post_rec / enrollment / claim / handoff / fallback。')
    return save('A1-父子图分层.svg', s)


# ---------- 2. 按决策权分三类：Agent / 子图 / 普通节点 ----------
def a2():
    s = head('八个节点里，一个 Agent、两个子图、五个普通节点', '区别只有一条：谁决定下一步。')
    s += box(40, 52, 190, 190, 'purple', 'Agent · 1 个', [
        'recommendation_plan',
        '= insurance_advisor',
        'create_agent 生成 Graph',
        'ReAct：模型自己选工具',
        '决策权：模型'])
    s += box(245, 52, 190, 190, 'teal', '子图 · 2 个', [
        'chitchat：单节点图',
        '3 轮封顶 + 引导回业务',
        'enrollment：七个节点',
        '核方案 → 确认 → 出单',
        '决策权：代码写死'])
    s += box(450, 52, 190, 190, 'amber', '普通节点 · 5 个', [
        'router：识别意图',
        'post_recommendation：判定',
        'claim / human_handoff：占位',
        'fallback：兜底文案',
        '决策权：一个函数'])
    s += box(40, 254, 600, 62, 'gray', '为什么这样分：决策权在谁手里', [
        '要模型自主决定「下一步做什么」→ 做成 Agent（ReAct），因为路径无法预先穷举',
        '顺序固定、不能交给模型 → 做成确定性图；只做一次判断或写固定文案 → 普通节点就够'])
    s += tail('子图 ≠ Agent：会不会自己选下一步，是唯一分界线。',
              'class 名不必对号入座——ChitChatAgent 是图，insurance_advisor 才是 Agent。')
    return save('A2-子图与节点清单.svg', s)


# ---------- 3. 循环流程图（计数分支） ----------
def a3():
    s = head('闲聊子图：三句话封顶，还要把人带回业务', '计数在 State 里跨轮累积，三条路径分别处理。')
    s += box(40, 48, 176, 66, 'blue', '入口', [
        '上一轮非 chitchat',
        '则 chitchat_count 归零'])
    s.append('<path d="M216 81L246 81" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#ar)"/>')
    s += box(246, 48, 168, 66, 'purple', '判断 count', [
        'MAX_CHITCHAT_COUNT=3',
        '看 State 里的计数'])
    s.append('<path d="M414 70L456 70" fill="none" stroke="#0F6E56" stroke-width="1.5" marker-end="url(#ar2)"/>')
    s.append('<path d="M414 96L434 96L434 132L456 132" fill="none" stroke="#A32D2D" stroke-width="1.5" marker-end="url(#ar)"/>')
    s += box(456, 48, 184, 66, 'teal', 'count < 3 · 调模型', [
        '系统提示词 + 全量历史',
        '回复后 count +1'])
    s += box(456, 122, 184, 66, 'red', 'count >= 3 · 固定话术', [
        '「买点保险吧哥，别聊了！」',
        '不再消耗模型调用'])
    s += box(40, 132, 380, 62, 'amber', '两条规则共用 social.py', [
        'route 命中寒暄 → 固定短句，不进闲聊节点',
        'chitchat 用同一份正则 → 决定回哪句话术'])
    s += box(40, 200, 600, 84, 'gray', '计数的三个细节', [
        '寒暄命中只写回、不自增——打招呼不算「缠着聊」',
        '超限后继续 +1，不截断——只判断「是否超过 3」',
        '上一轮非闲聊才归零——从别的工作流转来算重新开始'])
    s += tail('限流的目的不是省钱，是让对话始终朝业务走。',
              '实测：65 个 checkpoint 里没有任何 custom channel。')
    return save('A3-闲聊子图与计数.svg', s)


# ---------- 4. 八节点流程图 + 中文职责表 ----------
def a4():
    s = head('为什么不塞一个 Agent：八个节点各有明确职责', '上半是先后顺序，下半是每个节点干什么——拆的依据就是职责不同。')

    def node(x, y, w, h, color, name, size=9):
        fill, stroke, text = P[color]
        return [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}" stroke-width="0.5"/>',
                f'<text x="{x+w/2}" y="{y+h/2+size*0.36:.0f}" font-size="{size}" fill="{text}" text-anchor="middle">{e(name)}</text>']

    # 起止
    s += node(40, 48, 62, 30, 'gray', 'START')
    s.append('<path d="M102 63L118 63" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#ar)"/>')
    s += node(118, 48, 92, 30, 'blue', 'router')

    # 母线 + 五个分支
    s.append('<path d="M164 78L164 94" fill="none" stroke="#534AB7" stroke-width="1.2"/>')
    s.append('<path d="M84 94L540 94" fill="none" stroke="#534AB7" stroke-width="1.2"/>')
    branches = [
        (40, 92, 'chitchat'),
        (144, 130, 'recommendation_plan'),
        (284, 74, 'claim'),
        (368, 112, 'human_handoff'),
        (490, 86, 'fallback'),
    ]
    for x, w, name in branches:
        cx = x + w/2
        s.append(f'<path d="M{cx:.0f} 94L{cx:.0f} 106" fill="none" stroke="#534AB7" stroke-width="1.2" marker-end="url(#ar)"/>')
        s += node(x, 106, w, 34, 'purple' if name == 'recommendation_plan' else 'amber' if name in ('claim', 'human_handoff') else 'teal', name)

    # 推荐支线：post_recommendation → enrollment
    s.append('<path d="M209 140L209 158" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#ar)"/>')
    s += node(144, 158, 130, 30, 'teal', 'post_recommendation')
    s.append('<path d="M209 188L209 204" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#ar)"/>')
    s.append('<text x="216" y="201" font-size="9" fill="#0F6E56">有方案</text>')
    s += node(144, 204, 130, 30, 'teal', 'enrollment')

    # END
    s += node(560, 158, 62, 30, 'gray', 'END')
    s.append('<path d="M274 173L558 173" fill="none" stroke="#A32D2D" stroke-width="1.2" stroke-dasharray="4 3" marker-end="url(#ar)"/>')
    s.append('<text x="404" y="166" font-size="9" fill="#A32D2D">无方案 · 各业务支线也汇入</text>')

    # 职责表
    s.append('<text x="40" y="252" font-size="11" font-weight="500" fill="#26215C">每个节点干什么</text>')
    left = [
        ('router', '认意图、写工作流字段、决定跳哪'),
        ('chitchat', '闲聊，3 轮封顶后引导回业务'),
        ('recommendation_plan', '保险顾问，ReAct + 三工具'),
        ('post_recommendation', '判定本轮是否真新建了方案'),
    ]
    right = [
        ('enrollment', '投保：核方案、确认、出单'),
        ('claim / human_handoff', '理赔与转人工，当前占位'),
        ('fallback', '意图识别失败时的兜底'),
    ]
    for i, (n, d) in enumerate(left):
        y = 272 + i * 13
        s.append(f'<text x="40" y="{y}" font-size="9" fill="#0C447C">{e(n)}</text>')
        s.append(f'<text x="168" y="{y}" font-size="9" fill="#5F5E5A">{e(d)}</text>')
    for i, (n, d) in enumerate(right):
        y = 272 + i * 13
        s.append(f'<text x="370" y="{y}" font-size="9" fill="#0C447C">{e(n)}</text>')
        s.append(f'<text x="498" y="{y}" font-size="9" fill="#5F5E5A">{e(d)}</text>')

    s += tail('拆的依据不是「图好看」，是八个节点的职责本来就不同。',
              '实线 = 写在图里的边；虚线 = 判定后跳转。五类意图对应五个落点。')
    return save('A4-为何拆父子图.svg', s)


# ---------- 5. 中心辐射 ----------
def a5():
    s = head('State 是跨工作流唯一的共享白板', '中心是 State，四个字段各有职责；右侧是隔离机制。')
    s += box(238, 120, 204, 92, 'purple', 'InsuranceAgentState', ['跨工作流共享', 'MessagesState 子类'])
    s += box(40, 48, 176, 62, 'blue', 'messages', ['用户提问 / 历史回复'])
    s += box(464, 48, 176, 62, 'blue', 'workflow 字段', ['previous / active'])
    s += box(40, 226, 176, 62, 'amber', 'chitchat_count', ['跨轮累计，NotRequired'])
    s += box(464, 226, 176, 62, 'teal', 'additional_info', ['reducer 按消息 id 合并'])
    for x1, y1, x2, y2 in [(216, 79, 238, 130), (464, 79, 442, 130),
                            (216, 257, 238, 202), (464, 257, 442, 202)]:
        s.append(f'<path d="M{x1} {y1}L{x2} {y2}" fill="none" stroke="#534AB7" stroke-width="1.5"/>')
    s.append('<text x="40" y="314" font-size="9" fill="#5F5E5A">隔离机制：同一 thread_id 下靠 checkpoint_ns 隔离快照；子图 checkpointer=True 继承父图检查点，不接收实例</text>')
    s += tail('共享靠字段约定，隔离靠命名空间，两者不能混为一谈。',
              '输入分支：request.decision 存在走 Command(resume=...)，否则包成 HumanMessage。')
    return save('A5-状态流转.svg', s)


# ---------- 6. 图结构图（节点 + 边 + 图例） ----------
def a6():
    s = head('父图八个节点，静态边只有三条', '实线箭头 = 静态边；标注 goto = Command 动态跳转。')
    nodes = [(40, 'START'), (150, 'router'), (290, 'recommend'), (450, 'post_rec'), (570, 'END')]
    for x, t in nodes:
        s.append(f'<rect x="{x}" y="64" width="86" height="42" rx="8" fill="#FFFFFF" stroke="#185FA5" stroke-width="0.5"/>')
        s.append(f'<text x="{x+43}" y="90" font-size="10" fill="#0C447C" text-anchor="middle">{e(t)}</text>')
    for x1, x2, lab in [(126, 150, ''), (236, 290, 'goto'), (376, 450, '固定边'), (536, 570, '')]:
        s.append(f'<path d="M{x1} 85L{x2} 85" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#ar)"/>')
        if lab:
            s.append(f'<text x="{(x1+x2)/2:.0f}" y="77" font-size="9" fill="#534AB7" text-anchor="middle">{e(lab)}</text>')
    s += box(40, 138, 96, 50, 'red', 'fallback', ['兜底'])
    s += box(150, 138, 120, 50, 'teal', 'chitchat', ['寒暄 / 闲聊'])
    s += box(290, 138, 120, 50, 'amber', 'claim', ['占位'])
    s += box(430, 138, 120, 50, 'amber', 'human_handoff', ['占位'])
    s += box(40, 204, 600, 94, 'purple', 'Command(goto=...) 的三条理由', [
        'router 识别意图后要同时写工作流字段并跳转',
        'post_recommendation 要写 current_plan_id 和阶段再决定去向',
        '条件边只能跳，不能在跳的同时 update 状态'])
    s.append('<text x="40" y="314" font-size="9" fill="#5F5E5A">静态边共 4 条：START→router、业务→END、recommendation→post_rec；其余跳转全走 Command</text>')
    s += tail('固定流向用边，业务判断用 Command，别混着写。',
              '实测：父图 8 节点，静态边 4 条，其余跳转全走 Command。')
    return save('A6-父图八节点与跳转.svg', s)


# ---------- A7：判据框加宽，图例改单行 ----------
def a7():
    s = head('guard_intent 看的是 State，不是用户措辞', '同一句「帮我投保」，State 不同走不同分支。')
    s += box(250, 46, 180, 50, 'blue', 'intent = enrollment', ['用户说「帮我投保」'])
    s.append('<path d="M340 96L340 118" fill="none" stroke="#534AB7" stroke-width="1.5"/>')
    s += box(170, 118, 340, 48, 'purple', '判据：current_plan_id / enrollment_stage', [
        '只看 State 字段，不看用户措辞'])
    s.append('<path d="M260 166L160 204" fill="none" stroke="#A32D2D" stroke-width="1.5" marker-end="url(#ar)"/>')
    s.append('<text x="182" y="182" font-size="9" fill="#A32D2D">无方案</text>')
    s.append('<path d="M420 166L520 204" fill="none" stroke="#0F6E56" stroke-width="1.5" marker-end="url(#ar2)"/>')
    s.append('<text x="478" y="182" font-size="9" fill="#0F6E56">已出单</text>')
    s += box(40, 212, 240, 84, 'red', '改道 recommendation_plan', [
        '让 enrollment 空跑一趟，用户被拒一次才知道方向错',
        '在路由层引导，体验是「被带过去」'])
    s += box(400, 212, 240, 84, 'teal', '不改道，放行', [
        '让 enrollment 明确告知「保过了」并展示保单',
        '用户想听到确认，不是被悄悄支开'])
    s.append('<text x="40" y="314" font-size="9" fill="#5F5E5A">不把 has_plan 拼进提示词：那是把确定性判断交给概率模型，还可能忽略、理解偏差、白花 token</text>')
    s += tail('意图对不对取决于业务状态，所以守卫只能在路由层。',
              '代价：路由层开始承担业务判断，新增工作流要同步维护规则。')
    return save('A7-意图守卫.svg', s)
def a8():
    s = head('投保边界用三道门，各自防不同失效', '错配、过期、误授权——三道门逐个拦。')
    gates = [
        (40, 'blue', '第一道 · router 守卫', ['读 State 快照，轻量无 I/O', '防「意图与业务状态不匹配」', '局限：快照可能过期']),
        (245, 'purple', '第二道 · load_plan 对账', ['reconcile_stage 用库状态覆盖 State', '防快照过期与越权', '数据库是唯一真相']),
        (450, 'teal', '第三道 · confirm + 版本锁', ['interrupt 展示待投保项', 'pending_enroll + expected_version', '批准后才进 issue']),
    ]
    for x, c, t, ls in gates:
        s += box(x, 60, 190, 140, c, t, ls)
    s += arrow(230, 130, 245, 130, '')
    s += arrow(435, 130, 450, 130, '')
    s += box(40, 216, 600, 80, 'amber', '为什么版本锁是必要的', [
        '用户确认卡上看到 v4（保额 50 万），点确认到执行之间方案被 PUT 改成 v5（30 万）',
        '逐项 PATCH 没有版本概念 → 授权的是 A，发生的是 B',
        'expected_version 来自 confirm 前的 pending_enroll 快照，不是实时查库'])
    s += tail('三道门不是重复校验，是分别防错配、过期、误授权。',
              '版本冲突返回 409，提示重新确认——确认哪一版就只出哪一版。')
    return save('A8-投保三道门.svg', s)


# ---------- 9. 三列对照 ----------
def a9():
    s = head('状态共享是混合式，不是全量同 schema', '三种共享范围对应三种子图类型。')
    cols = [
        (40, 'blue', '全量共享', 'chitchat / enrollment', [
            'StateGraph(InsuranceAgentState)', '确定性图跨节点读写多字段', '适合需要业务状态的流程']),
        (245, 'teal', '只共享 messages', '推荐子图', [
            'create_agent 未传 state_schema', 'ReAct 只关心对话上下文', '把编排权交给模型就别指望它维护字段']),
        (450, 'amber', '旁路写回', 'additional_info', [
            '工具内 get_stream_writer 发事件', 'aupdate_state 按消息 id 写回', '工具执行时拿不到最终消息 id']),
    ]
    for x, c, t, sub, ls in cols:
        s += box(x, 56, 190, 174, c, t, [sub] + ls)
    s += box(40, 246, 600, 64, 'gray', '为什么不把引用直接塞进 messages', [
        '引用原文不适合进历史消息，会影响记忆；LLM 自然语言回复也不会把原文带回去',
        '必须按消息 id 落 State，否则刷新页面引用就丢了'])
    s += tail('共享范围跟子图类型走：确定性图给全量，ReAct 只给消息。',
              '实测：65 个 checkpoint 里没有任何 custom channel。')
    return save('A9-混合式状态共享.svg', s)


# ---------- 10. 上下双路径 ----------
def a10():
    s = head('出单不注册成工具，模型在物理上就看不到它', '同为写操作，方案与保单的待遇完全不同。')
    s += box(40, 52, 600, 108, 'teal', '写「意图」· 做成工具，带 interrupt', [
        'save_insurance_plan 写方案 → 可改可删，错了能纠正',
        '工具内 interrupt 把方案草稿以确认卡交用户',
        'approve 之后才真正落库；模型可以自主选择调用'])
    s.append('<path d="M40 176L640 176" fill="none" stroke="#B4B2A9" stroke-width="0.5" stroke-dasharray="4 4"/>')
    s.append('<text x="340" y="170" font-size="9" fill="#5F5E5A" text-anchor="middle">权限分界线</text>')
    s += box(40, 190, 600, 108, 'red', '写「权益」· 不做成工具', [
        'issue_plan 只是 InsurancePlanService 的方法，不在 tools.py',
        '唯一调用点：issue 节点的 approve 分支',
        '前置条件由代码判定：ENROLL_CONFIRM / pending_enroll / expected_version'])
    s += box(40, 306, 600, 14, 'gray', '', [])
    s += tail('写「意图」可以交给模型，写「权益」不行。',
              '保单没有删除接口，一次误调用不可逆——这是这条线的根因。')
    return save('A10-出单不做成工具.svg', s)


if __name__ == '__main__':
    made = [a1(), a2(), a3(), a4(), a5(), a6(), a7(), a8(), a9(), a10()]
    print(f'✓ 重画 {len(made)} 张')
    for m in made:
        print('  ', m)
