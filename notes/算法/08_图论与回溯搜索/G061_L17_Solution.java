/*
 * G061 | 17. 电话号码的字母组合 | 中等 | 力扣 Hot 100 · LeetCode 17 · 官方分类「回溯」
 * https://leetcode.cn/problems/letter-combinations-of-a-phone-number/
 *
 * 给定一个仅包含数字 2-9 的字符串，返回所有它能表示的字母组合。答案可以按 任意顺序 返回。
 *
 * 给出数字到字母的映射如下（与电话按键相同）。注意 1 不对应任何字母。
 *
 * 配图：https://pic.leetcode.cn/1752723054-mfIHZs-image.png
 *
 * 示例 1：
 *
 * 输入：digits = "23"
 * 输出：["ad","ae","af","bd","be","bf","cd","ce","cf"]
 *
 * 示例 2：
 *
 * 输入：digits = "2"
 * 输出：["a","b","c"]
 *
 * 提示：
 *
 * - 1 <= digits.length <= 4
 * - digits[i] 是范围 ['2', '9'] 的一个数字。
 */

import java.util.*;

public class G061_L17_Solution {

    public List<String> letterCombinations(String digits) {
        return null;
    }

    public static void main(String[] args) {
        G061_L17_Solution obj = new G061_L17_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        String digits = "23";
        System.out.println("letterCombinations = " + obj.letterCombinations(digits));
    }
}
