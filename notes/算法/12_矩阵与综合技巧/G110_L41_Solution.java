/*
 * G110 | 41. 缺失的第一个正数 | 困难 | 力扣 Hot 100 · LeetCode 41 · 官方分类「普通数组」
 * https://leetcode.cn/problems/first-missing-positive/
 *
 * 给你一个未排序的整数数组 nums ，请你找出其中没有出现的最小的正整数。
 *
 * 请你实现时间复杂度为 O(n) 并且只使用常数级别额外空间的解决方案。
 *
 * 示例 1：
 *
 * 输入：nums = [1,2,0]
 * 输出：3
 * 解释：范围 [1,2] 中的数字都在数组中。
 *
 * 示例 2：
 *
 * 输入：nums = [3,4,-1,1]
 * 输出：2
 * 解释：1 在数组中，但 2 没有。
 *
 * 示例 3：
 *
 * 输入：nums = [7,8,9,11,12]
 * 输出：1
 * 解释：最小的正数 1 没有出现。
 *
 * 提示：
 *
 * - 1 <= nums.length <= 10^5
 * - -2^31 <= nums[i] <= 2^31 - 1
 */

public class G110_L41_Solution {

    public int firstMissingPositive(int[] nums) {
        return 0;
    }

    public static void main(String[] args) {
        G110_L41_Solution obj = new G110_L41_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{1,2,0};
        System.out.println("firstMissingPositive = " + obj.firstMissingPositive(nums));
    }
}
