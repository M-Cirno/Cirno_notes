/*
 * G091 | 72. 编辑距离 | 中等 | 力扣 Hot 100 · LeetCode 72 · 官方分类「多维动态规划」
 * https://leetcode.cn/problems/edit-distance/
 *
 * 给你两个单词 word1 和 word2， 请返回将 word1 转换成 word2 所使用的最少操作数  。
 *
 * 你可以对一个单词进行如下三种操作：
 *
 * - 插入一个字符
 * - 删除一个字符
 * - 替换一个字符
 *
 * 示例 1：
 *
 * 输入：word1 = "horse", word2 = "ros"
 * 输出：3
 * 解释：
 * horse -> rorse (将 'h' 替换为 'r')
 * rorse -> rose (删除 'r')
 * rose -> ros (删除 'e')
 *
 * 示例 2：
 *
 * 输入：word1 = "intention", word2 = "execution"
 * 输出：5
 * 解释：
 * intention -> inention (删除 't')
 * inention -> enention (将 'i' 替换为 'e')
 * enention -> exention (将 'n' 替换为 'x')
 * exention -> exection (将 'n' 替换为 'c')
 * exection -> execution (插入 'u')
 *
 * 提示：
 *
 * - 0 <= word1.length, word2.length <= 500
 * - word1 和 word2 由小写英文字母组成
 */

public class G091_L72_Solution {

    public int minDistance(String word1, String word2) {
        return 0;
    }

    public static void main(String[] args) {
        G091_L72_Solution obj = new G091_L72_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        String word1 = "horse";
        String word2 = "ros";
        System.out.println("minDistance = " + obj.minDistance(word1, word2));
    }
}
