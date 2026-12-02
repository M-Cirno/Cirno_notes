/*
 * G054 | 236. 二叉树的最近公共祖先 | 中等 | 力扣 Hot 100 · LeetCode 236 · 官方分类「二叉树」
 * https://leetcode.cn/problems/lowest-common-ancestor-of-a-binary-tree/
 *
 * 给定一个二叉树, 找到该树中两个指定节点的最近公共祖先。
 *
 * [百度百科](https://baike.baidu.com/item/%E6%9C%80%E8%BF%91%E5%85%AC%E5%85%B1%E7%A5%96%E5%85%88/8918834?fr=aladdin)中最近公共祖先的定义为：“对于有根树 T 的两个节点 p、q，最近公共祖先表示为一个节点 x，满足 x 是 p、q 的祖先且 x 的深度尽可能大（一个节点也可以是它自己的祖先）。”
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2018/12/14/binarytree.png
 *
 * 输入：root = [3,5,1,6,2,0,8,null,null,7,4], p = 5, q = 1
 * 输出：3
 * 解释：节点 5 和节点 1 的最近公共祖先是节点 3 。
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2018/12/14/binarytree.png
 *
 * 输入：root = [3,5,1,6,2,0,8,null,null,7,4], p = 5, q = 4
 * 输出：5
 * 解释：节点 5 和节点 4 的最近公共祖先是节点 5 。因为根据定义最近公共祖先节点可以为节点本身。
 *
 * 示例 3：
 *
 * 输入：root = [1,2], p = 1, q = 2
 * 输出：1
 *
 * 提示：
 *
 * - 树中节点数目在范围 [2, 10^5] 内。
 * - -10^9 <= Node.val <= 10^9
 * - 所有 Node.val 互不相同 。
 * - p != q
 * - p 和 q 均存在于给定的二叉树中。
 */

public class G054_L236_Solution {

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

    public TreeNode lowestCommonAncestor(TreeNode root, TreeNode p, TreeNode q) {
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

    private static TreeNode findNode(TreeNode root, int val) {
        if (root == null) return null;
        if (root.val == val) return root;
        TreeNode left = findNode(root.left, val);
        return left != null ? left : findNode(root.right, val);
    }

    public static void main(String[] args) {
        G054_L236_Solution obj = new G054_L236_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        TreeNode root = buildTree(new Integer[]{3,5,1,6,2,0,8,null,null,7,4});
        TreeNode p = findNode(root, 5);
        TreeNode q = findNode(root, 1);
        System.out.println("lowestCommonAncestor = " + obj.lowestCommonAncestor(root, p, q));
    }
}
