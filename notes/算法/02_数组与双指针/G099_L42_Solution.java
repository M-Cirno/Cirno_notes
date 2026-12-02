/*
 * G099 | 42. 接雨水 | 困难 | 力扣 Hot 100 · LeetCode 42 · 官方分类「双指针」
 * https://leetcode.cn/problems/trapping-rain-water/
 *
 * 给定 n 个非负整数表示每个宽度为 1 的柱子的高度图，计算按此排列的柱子，下雨之后能接多少雨水。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.cn/aliyun-lc-upload/uploads/2018/10/22/rainwatertrap.png
 *
 * 输入：height = [0,1,0,2,1,0,1,3,2,1,2,1]
 * 输出：6
 * 解释：上面是由数组 [0,1,0,2,1,0,1,3,2,1,2,1] 表示的高度图，在这种情况下，可以接 6 个单位的雨水（蓝色部分表示雨水）。
 *
 * 示例 2：
 *
 * 输入：height = [4,2,0,3,2,5]
 * 输出：9
 *
 * 提示：
 *
 * - n == height.length
 * - 1 <= n <= 2 * 10^4
 * - 0 <= height[i] <= 10^5
 */

public class G099_L42_Solution {

    public int trap(int[] height) {
        return 0;
    }

    public static void main(String[] args) {
        G099_L42_Solution obj = new G099_L42_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] height = new int[]{0,1,0,2,1,0,1,3,2,1,2,1};
        System.out.println("trap = " + obj.trap(height));
    }
}
