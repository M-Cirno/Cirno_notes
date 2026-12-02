/*
 * G007 | 283. 移动零 | 简单 | 力扣 Hot 100 · LeetCode 283 · 官方分类「双指针」
 * https://leetcode.cn/problems/move-zeroes/
 *
 * 给定一个数组 nums，编写一个函数将所有 0 移动到数组的末尾，同时保持非零元素的相对顺序。
 *
 * 请注意 ，必须在不复制数组的情况下原地对数组进行操作。
 *
 * 示例 1:
 *
 * 输入: nums = [0,1,0,3,12]
 * 输出: [1,3,12,0,0]
 *
 * 示例 2:
 *
 * 输入: nums = [0]
 * 输出: [0]
 *
 * 提示:
 *
 * - 1 <= nums.length <= 10^4
 * - -2^31 <= nums[i] <= 2^31 - 1
 *
 * 进阶：你能尽量减少完成的操作次数吗？
 */

public class G007_L283_Solution {

    public void moveZeroes(int[] nums) {
    }

    public static void main(String[] args) {
        G007_L283_Solution obj = new G007_L283_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{0,1,0,3,12};
        obj.moveZeroes(nums);
    }
}
