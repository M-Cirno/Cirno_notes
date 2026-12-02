/*
 * G034 | 438. 找到字符串中所有字母异位词 | 中等 | 力扣 Hot 100 · LeetCode 438 · 官方分类「滑动窗口」
 * https://leetcode.cn/problems/find-all-anagrams-in-a-string/
 *
 * 给定两个字符串 s 和 p，找到 s中所有 p的 异位词 的子串，返回这些子串的起始索引。不考虑答案输出的顺序。
 *
 * 示例 1:
 *
 * 输入: s = "cbaebabacd", p = "abc"
 * 输出: [0,6]
 * 解释:
 * 起始索引等于 0 的子串是 "cba", 它是 "abc" 的异位词。
 * 起始索引等于 6 的子串是 "bac", 它是 "abc" 的异位词。
 *
 *  示例 2:
 *
 * 输入: s = "abab", p = "ab"
 * 输出: [0,1,2]
 * 解释:
 * 起始索引等于 0 的子串是 "ab", 它是 "ab" 的异位词。
 * 起始索引等于 1 的子串是 "ba", 它是 "ab" 的异位词。
 * 起始索引等于 2 的子串是 "ab", 它是 "ab" 的异位词。
 *
 * 提示:
 *
 * - 1 <= s.length, p.length <= 3 * 10^4
 * - s 和 p 仅包含小写字母
 */

import java.util.*;

public class G034_L438_Solution {

    public List<Integer> findAnagrams(String s, String p) {
        return null;
    }

    public static void main(String[] args) {
        G034_L438_Solution obj = new G034_L438_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        String s = "cbaebabacd";
        String p = "abc";
        System.out.println("findAnagrams = " + obj.findAnagrams(s, p));
    }
}
