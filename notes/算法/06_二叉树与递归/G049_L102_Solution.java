/*
 * G049 | 102. 二叉树的层序遍历 | 中等 | 力扣 Hot 100 · LeetCode 102 · 官方分类「二叉树」
 * https://leetcode.cn/problems/binary-tree-level-order-traversal/
 *
 * 给你二叉树的根节点 root ，返回其节点值的 层序遍历 。 （即逐层地，从左到右访问所有节点）。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/02/19/tree1.jpg
 *
 * 输入：root = [3,9,20,null,null,15,7]
 * 输出：[[3],[9,20],[15,7]]
 *
 * 示例 2：
 *
 * 输入：root = [1]
 * 输出：[[1]]
 *
 * 示例 3：
 *
 * 输入：root = []
 * 输出：[]
 *
 * 提示：
 *
 * - 树中节点数目在范围 [0, 2000] 内
 * - -1000 <= Node.val <= 1000
 */

import java.util.*;

public class G049_L102_Solution {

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

    public List<List<Integer>> levelOrder(TreeNode root) {
        return null;
    }

    private static TreeNode buildTree(Integer... vals) {
        if (vals.length == 0 || vals[0] == null) return null;
        TreeNode root = new TreeNode(vals[0]);
        java.util.Queue<TreeNode> q = new java.util.LinkedList<>();
        q.offer(root);
        int i = 1;
        while (i < vals.length && !q.isEmpty()) {
            TreeNode cur = q.poll();
            if (i < vals.length && vals[i] != null) {
                cur.left = new TreeNode(vals[i]); q.offer(cur.left);
            }
            i++;
            if (i < vals.length && vals[i] != null) {
                cur.right = new TreeNode(vals[i]); q.offer(cur.right);
            }
            i++;
        }
        return root;
    }

    public static void main(String[] args) {
        G049_L102_Solution obj = new G049_L102_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{3,9,20,null,null,15,7});
        System.out.println("levelOrder = " + obj.levelOrder(root));
    }
}
