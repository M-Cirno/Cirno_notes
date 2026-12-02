/*
 * G062 | 22. 括号生成 | 中等 | 力扣 Hot 100 · LeetCode 22 · 官方分类「回溯」
 * https://leetcode.cn/problems/generate-parentheses/
 *
 * 数字 n 代表生成括号的对数，请你设计一个函数，用于能够生成所有可能的并且 有效的 括号组合。
 *
 * 示例 1：
 *
 * 输入：n = 3
 * 输出：["((()))","(()())","(())()","()(())","()()()"]
 *
 * 示例 2：
 *
 * 输入：n = 1
 * 输出：["()"]
 *
 * 提示：
 *
 * - 1 <= n <= 8
 */

import java.util.*;

public class G062_L22_Solution {

    public List<String> generateParenthesis(int n) {
        return null;
    }

    public static void main(String[] args) {
        G062_L22_Solution obj = new G062_L22_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int n = 3;
        System.out.println("generateParenthesis = " + obj.generateParenthesis(n));
    }
}
