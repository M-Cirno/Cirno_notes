/*
 * G018 | 108. 将有序数组转换为二叉搜索树 | 简单 | 力扣 Hot 100 · LeetCode 108 · 官方分类「二叉树」
 * https://leetcode.cn/problems/convert-sorted-array-to-binary-search-tree/
 *
 * 给你一个整数数组 nums ，其中元素已经按 升序 排列，请你将其转换为一棵 平衡 二叉搜索树。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/02/18/btree1.jpg
 *
 * 输入：nums = [-10,-3,0,5,9]
 * 输出：[0,-3,9,-10,null,5]
 * 解释：[0,-10,5,null,-3,null,9] 也将被视为正确答案：
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/02/18/btree.jpg
 *
 * 输入：nums = [1,3]
 * 输出：[3,1]
 * 解释：[1,null,3] 和 [3,1] 都是高度平衡二叉搜索树。
 *
 * 提示：
 *
 * - 1 <= nums.length <= 10^4
 * - -10^4 <= nums[i] <= 10^4
 * - nums 按 严格递增 顺序排列
 */

public class G018_L108_Solution {

    public static class TreeNode {
        int val;
        TreeNode left;
        TreeNode right;
        TreeNode() {}
        TreeNode(int val) { this.val = val; }
        TreeNode(int val, TreeNode left, TreeNode right) {
            this.val = val; this.left = left; this.right = right;
        }
    }

    public TreeNode sortedArrayToBST(int[] nums) {
        return null;
    }

    public static void main(String[] args) {
        G018_L108_Solution obj = new G018_L108_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] nums = new int[]{-10,-3,0,5,9};
        System.out.println("sortedArrayToBST = " + obj.sortedArrayToBST(nums));
    }
}
