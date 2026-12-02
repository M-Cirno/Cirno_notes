/*
 * G048 | 98. 验证二叉搜索树 | 中等 | 力扣 Hot 100 · LeetCode 98 · 官方分类「二叉树」
 * https://leetcode.cn/problems/validate-binary-search-tree/
 *
 * 给你一个二叉树的根节点 root ，判断其是否是一个有效的二叉搜索树。
 *
 * 有效 二叉搜索树定义如下：
 *
 * - 节点的左子树只包含 严格小于 当前节点的数。
 * - 节点的右子树只包含 严格大于 当前节点的数。
 * - 所有左子树和右子树自身必须也是二叉搜索树。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/12/01/tree1.jpg
 *
 * 输入：root = [2,1,3]
 * 输出：true
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/12/01/tree2.jpg
 *
 * 输入：root = [5,1,4,null,null,3,6]
 * 输出：false
 * 解释：根节点的值是 5 ，但是右子节点的值是 4 。
 *
 * 提示：
 *
 * - 树中节点数目范围在[1, 10^4] 内
 * - -2^31 <= Node.val <= 2^31 - 1
 */

public class G048_L98_Solution {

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

    public boolean isValidBST(TreeNode root) {
        return false;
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
        G048_L98_Solution obj = new G048_L98_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{2,1,3});
        System.out.println("isValidBST = " + obj.isValidBST(root));
    }
}
