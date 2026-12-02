/*
 * G035 | 560. 和为 K 的子数组 | 中等 | 力扣 Hot 100 · LeetCode 560 · 官方分类「子串」
 * https://leetcode.cn/problems/subarray-sum-equals-k/
 *
 * 给你一个整数数组 nums 和一个整数 k ，请你统计并返回 该数组中和为 k的子数组的个数 。
 *
 * 子数组是数组中元素的连续非空序列。
 *
 * 示例 1：
 *
 * 输入：nums = [1,1,1], k = 2
 * 输出：2
 *
 * 示例 2：
 *
 * 输入：nums = [1,2,3], k = 3
 * 输出：2
 *
 * 提示：
 *
 * - 1 <= nums.length <= 2 * 10^4
 * - -1000 <= nums[i] <= 1000
 * - -10^7 <= k <= 10^7
 */

public class G035_L560_Solution {

    public int subarraySum(int[] nums, int k) {
        return 0;
    }

    public static void main(String[] args) {
        G035_L560_Solution obj = new G035_L560_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{1,1,1};
        int k = 2;
        System.out.println("subarraySum = " + obj.subarraySum(nums, k));
    }
}
