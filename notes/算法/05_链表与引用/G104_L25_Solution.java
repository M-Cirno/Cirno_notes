/*
 * G104 | 25. K 个一组翻转链表 | 困难 | 力扣 Hot 100 · LeetCode 25 · 官方分类「链表」
 * https://leetcode.cn/problems/reverse-nodes-in-k-group/
 *
 * 给你链表的头节点 head ，每 k 个节点一组进行翻转，请你返回修改后的链表。
 *
 * k 是一个正整数，它的值小于或等于链表的长度。如果节点总数不是 k 的整数倍，那么请将最后剩余的节点保持原有顺序。
 *
 * 你不能只是单纯的改变节点内部的值，而是需要实际进行节点交换。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/10/03/reverse_ex1.jpg
 *
 * 输入：head = [1,2,3,4,5], k = 2
 * 输出：[2,1,4,3,5]
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/10/03/reverse_ex2.jpg
 *
 * 输入：head = [1,2,3,4,5], k = 3
 * 输出：[3,2,1,4,5]
 *
 * 提示：
 *
 * - 链表中的节点数目为 n
 * - 1 <= k <= n <= 5000
 * - 0 <= Node.val <= 1000
 *
 * 进阶：你可以设计一个只用 O(1) 额外内存空间的算法解决此问题吗？
 */

public class G104_L25_Solution {

    public static class ListNode {
        int val;
        ListNode next;
        ListNode() {}
        ListNode(int val) { this.val = val; }
        ListNode(int val, ListNode next) { this.val = val; this.next = next; }
    }

    public ListNode reverseKGroup(ListNode head, int k) {
        return null;
    }

    private static ListNode buildList(int... vals) {
        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;
        for (int v : vals) { cur.next = new ListNode(v); cur = cur.next; }
        return dummy.next;
    }

    public static void main(String[] args) {
        G104_L25_Solution obj = new G104_L25_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        ListNode head = buildList(new int[]{1,2,3,4,5});
        int k = 2;
        System.out.println("reverseKGroup = " + obj.reverseKGroup(head, k));
    }
}
