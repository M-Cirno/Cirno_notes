/*
 * G096 | 54. 螺旋矩阵 | 中等 | 力扣 Hot 100 · LeetCode 54 · 官方分类「矩阵」
 * https://leetcode.cn/problems/spiral-matrix/
 *
 * 给你一个 m 行 n 列的矩阵 matrix ，请按照 顺时针螺旋顺序 ，返回矩阵中的所有元素。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/11/13/spiral1.jpg
 *
 * 输入：matrix = [[1,2,3],[4,5,6],[7,8,9]]
 * 输出：[1,2,3,6,9,8,7,4,5]
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/11/13/spiral.jpg
 *
 * 输入：matrix = [[1,2,3,4],[5,6,7,8],[9,10,11,12]]
 * 输出：[1,2,3,4,8,12,11,10,9,5,6,7]
 *
 * 提示：
 *
 * - m == matrix.length
 * - n == matrix[i].length
 * - 1 <= m, n <= 10
 * - -100 <= matrix[i][j] <= 100
 */

import java.util.*;

public class G096_L54_Solution {

    public List<Integer> spiralOrder(int[][] matrix) {
        return null;
    }

    public static void main(String[] args) {
        G096_L54_Solution obj = new G096_L54_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[][] matrix = new int[][]{{1,2,3},{4,5,6},{7,8,9}};
        System.out.println("spiralOrder = " + obj.spiralOrder(matrix));
    }
}
