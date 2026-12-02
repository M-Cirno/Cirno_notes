/*
 * G064 | 46. 全排列 | 中等 | 力扣 Hot 100 · LeetCode 46 · 官方分类「回溯」
 * https://leetcode.cn/problems/permutations/
 *
 * 给定一个不含重复数字的数组 nums ，返回其 所有可能的全排列 。你可以 按任意顺序 返回答案。
 *
 * 示例 1：
 *
 * 输入：nums = [1,2,3]
 * 输出：[[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]
 *
 * 示例 2：
 *
 * 输入：nums = [0,1]
 * 输出：[[0,1],[1,0]]
 *
 * 示例 3：
 *
 * 输入：nums = [1]
 * 输出：[[1]]
 *
 * 提示：
 *
 * - 1 <= nums.length <= 6
 * - -10 <= nums[i] <= 10
 * - nums 中的所有整数 互不相同
 */

import java.util.*;

public class G064_L46_Solution {

    public List<List<Integer>> permute(int[] nums) {
        return null;
    }

    public static void main(String[] args) {
        G064_L46_Solution obj = new G064_L46_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{1,2,3};
        System.out.println("permute = " + obj.permute(nums));
    }
}
