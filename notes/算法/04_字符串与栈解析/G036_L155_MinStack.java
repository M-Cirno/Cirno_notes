/*
 * G036 | 155. 最小栈 | 中等 | 力扣 Hot 100 · LeetCode 155 · 官方分类「栈」
 * https://leetcode.cn/problems/min-stack/
 *
 * 设计一个支持 push ，pop ，top 操作，并能在常数时间内检索到最小元素的栈。
 *
 * 实现 MinStack 类:
 *
 * - MinStack() 初始化堆栈对象。
 * - void push(int value) 将元素 value 推入堆栈。
 * - void pop() 删除堆栈顶部的元素。
 * - int top() 获取堆栈顶部的元素。
 * - int getMin() 获取堆栈中的最小元素。
 *
 * 示例 1:
 *
 * 输入：
 * ["MinStack","push","push","push","getMin","pop","top","getMin"]
 * [[],[-2],[0],[-3],[],[],[],[]]
 *
 * 输出：
 * [null,null,null,null,-3,null,0,-2]
 *
 * 解释：
 * MinStack minStack = new MinStack();
 * minStack.push(-2);
 * minStack.push(0);
 * minStack.push(-3);
 * minStack.getMin();   --> 返回 -3.
 * minStack.pop();
 * minStack.top();      --> 返回 0.
 * minStack.getMin();   --> 返回 -2.
 *
 * 提示：
 *
 * - -2^31 <= val <= 2^31 - 1
 * - pop、top 和 getMin 操作总是在 非空栈 上调用
 * - push, pop, top, and getMin最多被调用 3 * 10^4 次
 */

public class G036_L155_MinStack {

    public void push(int value) {
    }

    public void pop() {
    }

    public int top() {
        return 0;
    }

    public int getMin() {
        return 0;
    }

    public static void main(String[] args) {
        G036_L155_MinStack obj = new G036_L155_MinStack();
        // 按题面示例的操作序列调用
        obj.push(-2);
        obj.push(0);
        obj.push(-3);
        System.out.println("getMin = " + obj.getMin());
        obj.pop();
        System.out.println("top = " + obj.top());
        System.out.println("getMin = " + obj.getMin());
    }
}
