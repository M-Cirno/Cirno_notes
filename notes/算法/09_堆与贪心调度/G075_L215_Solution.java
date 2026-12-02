/*
 * G075 | 215. 数组中的第 K 个最大元素 | 中等 | 力扣 Hot 100 · LeetCode 215 · 官方分类「堆」
 * https://leetcode.cn/problems/kth-largest-element-in-an-array/
 *
 * 给定整数数组 nums 和整数 k，请返回数组中第 k 个最大的元素。
 *
 * 请注意，你需要找的是数组排序后的第 k 个最大的元素，而不是第 k 个不同的元素。
 *
 * 你必须设计并实现时间复杂度为 O(n) 的算法解决此问题。
 *
 * 示例 1:
 *
 * 输入: [3,2,1,5,6,4], k = 2
 * 输出: 5
 *
 * 示例 2:
 *
 * 输入: [3,2,3,1,2,4,5,5,6], k = 4
 * 输出: 4
 *
 * 提示：
 *
 * - 1 <= k <= nums.length <= 10^5
 * - -10^4 <= nums[i] <= 10^4
 */

public class G075_L215_Solution {

    public int findKthLargest(int[] nums, int k) {
        return 0;
    }

    public static void main(String[] args) {
        G075_L215_Solution obj = new G075_L215_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{3,2,1,5,6,4};
        int k = 2;
        System.out.println("findKthLargest = " + obj.findKthLargest(nums, k));
    }
}
