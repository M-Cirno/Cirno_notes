#!/usr/bin/env python3
"""修正 A1/A3/A6/A7 的文字重叠。

修复要点：
- A1：箭头标签移出框体，放到箭头右侧空白处
- A3：删掉指向标题的无意义箭头；分支标签写进框标题，去掉压线的「是/否」
- A6：Command 框缩短，图例改为单行文字，取消与正文重叠的框
- A7：判据框加宽防溢出；图例同样改为单行文字

内容区统一压在 y < 320，分隔线 y=326。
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
        assert ly <= y + h - 4, f'文字溢出框: {title} line{i} y={ly} box_h={h}'
        c = '#5F5E5A' if line.startswith('·') else text
        t = line[1:] if line.startswith('·') else line
        out.append(f'<text x="{x+14}" y="{ly}" font-size="9" fill="{c}">{e(t)}</text>')
    return out


def save(name, s):
    (OUT / name).write_text('\n'.join(s) + '\n', encoding='utf-8')
    return name


# ---------- A1：标签移到框外右侧 ----------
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
    s.append('<path d="M340 206L340 224" fill="none" stroke="#534AB7" stroke-width="1.5" marker-end="url(#ar)"/>')
    s.append('<text x="350" y="220" font-size="9" fill="#534AB7">子图节点</text>')
    s += box(40, 232, 600, 84, 'teal', '业务层 · 子图各自演进', [
        '闲聊子图：短回复 + 3 轮封顶 + 引导回业务',
        '顾问子图：create_agent + 工具 + 方案 interrupt',
        'claim / human_handoff 占位；项目现状补 enrollment 子图'])
    s += tail('职责隔离是主线：入口只有一个，业务各自独立。',
              '课堂文档口径：先接入闲聊与保险顾问两个子 Agent，其余为占位。')
    return save('A1-父子图分层.svg', s)


# ---------- A3：删多余箭头，分支标签写进标题 ----------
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


# ---------- A6：图例改单行，Command 框缩短 ----------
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


if __name__ == '__main__':
    for f in [a1(), a3(), a6(), a7()]:
        print('✓', f)
