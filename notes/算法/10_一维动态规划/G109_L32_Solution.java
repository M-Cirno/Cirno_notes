/*
 * G109 | 32. 最长有效括号 | 困难 | 力扣 Hot 100 · LeetCode 32 · 官方分类「动态规划」
 * https://leetcode.cn/problems/longest-valid-parentheses/
 *
 * 给你一个只包含 '(' 和 ')' 的字符串，找出最长有效（格式正确且连续）括号 子串 的长度。
 *
 * 左右括号匹配，即每个左括号都有对应的右括号将其闭合的字符串是格式正确的，比如 "(()())"。
 *
 * 示例 1：
 *
 * 输入：s = "(()"
 * 输出：2
 * 解释：最长有效括号子串是 "()"
 *
 * 示例 2：
 *
 * 输入：s = ")()())"
 * 输出：4
 * 解释：最长有效括号子串是 "()()"
 *
 * 示例 3：
 *
 * 输入：s = ""
 * 输出：0
 *
 * 提示：
 *
 * - 0 <= s.length <= 3 * 10^4
 * - s[i] 为 '(' 或 ')'
 */

public class G109_L32_Solution {

    public int longestValidParentheses(String s) {
        return 0;
    }

    public static void main(String[] args) {
        G109_L32_Solution obj = new G109_L32_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        String s = "(()";
        System.out.println("longestValidParentheses = " + obj.longestValidParentheses(s));
    }
}
