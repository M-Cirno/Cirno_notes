/*
 * G024 | 118. 杨辉三角 | 简单 | 力扣 Hot 100 · LeetCode 118 · 官方分类「动态规划」
 * https://leetcode.cn/problems/pascals-triangle/
 *
 * 给定一个非负整数 numRows。
 *
 * 返回「杨辉三角」的前 numRows 行。
 *
 * 在「杨辉三角」中，每个数是它左上方和右上方的数的和。
 *
 * 配图：https://pic.leetcode.cn/1626927345-DZmfxB-PascalTriangleAnimated2.gif
 *
 * 示例 1:
 *
 * 输入: numRows = 5
 * 输出: [[1],[1,1],[1,2,1],[1,3,3,1],[1,4,6,4,1]]
 *
 * 示例 2:
 *
 * 输入: numRows = 1
 * 输出: [[1]]
 *
 * 提示:
 *
 * - 1 <= numRows <= 30
 */

import java.util.*;

public class G024_L118_Solution {

    public List<List<Integer>> generate(int numRows) {
        return null;
    }

    public static void main(String[] args) {
        G024_L118_Solution obj = new G024_L118_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int numRows = 5;
        System.out.println("generate = " + obj.generate(numRows));
    }
}
