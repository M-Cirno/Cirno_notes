/*
 * G088 | 5. 最长回文子串 | 中等 | 力扣 Hot 100 · LeetCode 5 · 官方分类「多维动态规划」
 * https://leetcode.cn/problems/longest-palindromic-substring/
 *
 * 给你一个字符串 s，找到 s 中最长的 回文 子串。
 *
 * 示例 1：
 *
 * 输入：s = "babad"
 * 输出："bab"
 * 解释："aba" 同样是符合题意的答案。
 *
 * 示例 2：
 *
 * 输入：s = "cbbd"
 * 输出："bb"
 *
 * 提示：
 *
 * - 1 <= s.length <= 1000
 * - s 仅由数字和英文字母组成
 */

public class G088_L5_Solution {

    public String longestPalindrome(String s) {
        return null;
    }

    public static void main(String[] args) {
        G088_L5_Solution obj = new G088_L5_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        String s = "babad";
        System.out.println("longestPalindrome = " + obj.longestPalindrome(s));
    }
}
