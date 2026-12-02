/*
 * G003 | 169. 多数元素 | 简单 | 力扣 Hot 100 · LeetCode 169 · 官方分类「技巧」
 * https://leetcode.cn/problems/majority-element/
 *
 * 给定一个大小为 n 的数组 nums ，返回其中的多数元素。多数元素是指在数组中出现次数 大于 ⌊ n/2 ⌋ 的元素。
 *
 * 你可以假设数组是非空的，并且给定的数组总是存在多数元素。
 *
 * 示例 1：
 *
 * 输入：nums = [3,2,3]
 * 输出：3
 *
 * 示例 2：
 *
 * 输入：nums = [2,2,1,1,1,2,2]
 * 输出：2
 *
 * 提示：
 *
 * - n == nums.length
 * - 1 <= n <= 5 * 10^4
 * - -10^9 <= nums[i] <= 10^9
 * - 输入保证数组中一定有一个多数元素。
 *
 * 进阶：尝试设计时间复杂度为 O(n)、空间复杂度为 O(1) 的算法解决此问题。
 */

public class G003_L169_Solution {

    public int majorityElement(int[] nums) {
        return 0;
    }

    public static void main(String[] args) {
        G003_L169_Solution obj = new G003_L169_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{3,2,3};
        System.out.println("majorityElement = " + obj.majorityElement(nums));
    }
}
