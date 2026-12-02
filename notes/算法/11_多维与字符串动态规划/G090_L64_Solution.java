/*
 * G090 | 64. 最小路径和 | 中等 | 力扣 Hot 100 · LeetCode 64 · 官方分类「多维动态规划」
 * https://leetcode.cn/problems/minimum-path-sum/
 *
 * 给定一个包含非负整数的 m x n 网格 grid ，请找出一条从左上角到右下角的路径，使得路径上的数字总和为最小。
 *
 * 说明：每次只能向下或者向右移动一步。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/11/05/minpath.jpg
 *
 * 输入：grid = [[1,3,1],[1,5,1],[4,2,1]]
 * 输出：7
 * 解释：因为路径 1→3→1→1→1 的总和最小。
 *
 * 示例 2：
 *
 * 输入：grid = [[1,2,3],[4,5,6]]
 * 输出：12
 *
 * 提示：
 *
 * - m == grid.length
 * - n == grid[i].length
 * - 1 <= m, n <= 200
 * - 0 <= grid[i][j] <= 200
 */

public class G090_L64_Solution {

    public int minPathSum(int[][] grid) {
        return 0;
    }

    public static void main(String[] args) {
        G090_L64_Solution obj = new G090_L64_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[][] grid = new int[][]{{1,3,1},{1,5,1},{4,2,1}};
        System.out.println("minPathSum = " + obj.minPathSum(grid));
    }
}
