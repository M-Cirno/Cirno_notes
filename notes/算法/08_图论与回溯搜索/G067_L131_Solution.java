/*
 * G067 | 131. 分割回文串 | 中等 | 力扣 Hot 100 · LeetCode 131 · 官方分类「回溯」
 * https://leetcode.cn/problems/palindrome-partitioning/
 *
 * 给你一个字符串 s，请你将 s 分割成一些 子串，使每个子串都是 回文串 。返回 s 所有可能的分割方案。
 *
 * 示例 1：
 *
 * 输入：s = "aab"
 * 输出：[["a","a","b"],["aa","b"]]
 *
 * 示例 2：
 *
 * 输入：s = "a"
 * 输出：[["a"]]
 *
 * 提示：
 *
 * - 1 <= s.length <= 16
 * - s 仅由小写英文字母组成
 */

import java.util.*;

public class G067_L131_Solution {

    public List<List<String>> partition(String s) {
        return null;
    }

    public static void main(String[] args) {
        G067_L131_Solution obj = new G067_L131_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        String s = "aab";
        System.out.println("partition = " + obj.partition(s));
    }
}
