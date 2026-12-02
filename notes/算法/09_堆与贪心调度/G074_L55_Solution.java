/*
 * G074 | 55. 跳跃游戏 | 中等 | 力扣 Hot 100 · LeetCode 55 · 官方分类「贪心算法」
 * https://leetcode.cn/problems/jump-game/
 *
 * 给你一个非负整数数组 nums ，你最初位于数组的 第一个下标 。数组中的每个元素代表你在该位置可以跳跃的最大长度。
 *
 * 判断你是否能够到达最后一个下标，如果可以，返回 true ；否则，返回 false 。
 *
 * 示例 1：
 *
 * 输入：nums = [2,3,1,1,4]
 * 输出：true
 * 解释：可以先跳 1 步，从下标 0 到达下标 1, 然后再从下标 1 跳 3 步到达最后一个下标。
 *
 * 示例 2：
 *
 * 输入：nums = [3,2,1,0,4]
 * 输出：false
 * 解释：无论怎样，总会到达下标为 3 的位置。但该下标的最大跳跃长度是 0 ， 所以永远不可能到达最后一个下标。
 *
 * 提示：
 *
 * - 1 <= nums.length <= 10^4
 * - 0 <= nums[i] <= 10^5
 */

public class G074_L55_Solution {

    public boolean canJump(int[] nums) {
        return false;
    }

    public static void main(String[] args) {
        G074_L55_Solution obj = new G074_L55_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{2,3,1,1,4};
        System.out.println("canJump = " + obj.canJump(nums));
    }
}
