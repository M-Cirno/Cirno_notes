/*
 * G102 | 84. 柱状图中最大的矩形 | 困难 | 力扣 Hot 100 · LeetCode 84 · 官方分类「栈」
 * https://leetcode.cn/problems/largest-rectangle-in-histogram/
 *
 * 给定 n 个非负整数，用来表示柱状图中各个柱子的高度。每个柱子彼此相邻，且宽度为 1 。
 *
 * 求在该柱状图中，能够勾勒出来的矩形的最大面积。
 *
 * 示例 1:
 *
 * 配图：https://assets.leetcode.com/uploads/2021/01/04/histogram.jpg
 *
 * 输入：heights = [2,1,5,6,2,3]
 * 输出：10
 * 解释：最大的矩形为图中红色区域，面积为 10
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/01/04/histogram-1.jpg
 *
 * 输入： heights = [2,4]
 * 输出： 4
 *
 * 提示：
 *
 * - 1 <= heights.length <=10^5
 * - 0 <= heights[i] <= 10^4
 */

public class G102_L84_Solution {

    public int largestRectangleArea(int[] heights) {
        return 0;
    }

    public static void main(String[] args) {
        G102_L84_Solution obj = new G102_L84_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] heights = new int[]{2,1,5,6,2,3};
        System.out.println("largestRectangleArea = " + obj.largestRectangleArea(heights));
    }
}
