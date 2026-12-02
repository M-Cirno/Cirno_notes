/*
 * G015 | 94. 二叉树的中序遍历 | 简单 | 力扣 Hot 100 · LeetCode 94 · 官方分类「二叉树」
 * https://leetcode.cn/problems/binary-tree-inorder-traversal/
 *
 * 给定一个二叉树的根节点 root ，返回 它的 中序 遍历 。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/09/15/inorder_1.jpg
 *
 * 输入：root = [1,null,2,3]
 * 输出：[1,3,2]
 *
 * 示例 2：
 *
 * 输入：root = []
 * 输出：[]
 *
 * 示例 3：
 *
 * 输入：root = [1]
 * 输出：[1]
 *
 * 提示：
 *
 * - 树中节点数目在范围 [0, 100] 内
 * - -100 <= Node.val <= 100
 *
 * 进阶: 递归算法很简单，你可以通过迭代算法完成吗？
 */

import java.util.*;

public class G015_L94_Solution {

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

    public List<Integer> inorderTraversal(TreeNode root) {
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
        G015_L94_Solution obj = new G015_L94_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{1,null,2,3});
        System.out.println("inorderTraversal = " + obj.inorderTraversal(root));
    }
}
