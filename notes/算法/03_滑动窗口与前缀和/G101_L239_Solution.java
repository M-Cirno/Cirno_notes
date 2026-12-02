/*
 * G101 | 239. 滑动窗口最大值 | 困难 | 力扣 Hot 100 · LeetCode 239 · 官方分类「子串」
 * https://leetcode.cn/problems/sliding-window-maximum/
 *
 * 给你一个整数数组 nums，有一个大小为 k 的滑动窗口从数组的最左侧移动到数组的最右侧。你只可以看到在滑动窗口内的 k 个数字。滑动窗口每次只向右移动一位。
 *
 * 返回 滑动窗口中的最大值 。
 *
 * 示例 1：
 *
 * 输入：nums = [1,3,-1,-3,5,3,6,7], k = 3
 * 输出：[3,3,5,5,6,7]
 * 解释：
 * 滑动窗口的位置                最大值
 * [1  3  -1] -3  5  3  6  7       3
 *  1 [3  -1  -3] 5  3  6  7       3
 *  1  3 [-1  -3  5] 3  6  7       5
 *  1  3  -1 [-3  5  3] 6  7       5
 *  1  3  -1  -3 [5  3  6] 7       6
 *  1  3  -1  -3  5 [3  6  7]      7
 *
 * 示例 2：
 *
 * 输入：nums = [1], k = 1
 * 输出：[1]
 *
 * 提示：
 *
 * - 1 <= nums.length <= 10^5
 * - -10^4 <= nums[i] <= 10^4
 * - 1 <= k <= nums.length
 */

public class G101_L239_Solution {

    public int[] maxSlidingWindow(int[] nums, int k) {
        return null;
    }

    public static void main(String[] args) {
        G101_L239_Solution obj = new G101_L239_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{1,3,-1,-3,5,3,6,7};
        int k = 3;
        System.out.println("maxSlidingWindow = " + obj.maxSlidingWindow(nums, k));
    }
}
