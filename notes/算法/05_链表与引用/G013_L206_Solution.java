/*
 * G013 | 206. 反转链表 | 简单 | 力扣 Hot 100 · LeetCode 206 · 官方分类「链表」
 * https://leetcode.cn/problems/reverse-linked-list/
 *
 * 给你单链表的头节点 head ，请你反转链表，并返回反转后的链表。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/02/19/rev1ex1.jpg
 *
 * 输入：head = [1,2,3,4,5]
 * 输出：[5,4,3,2,1]
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/02/19/rev1ex2.jpg
 *
 * 输入：head = [1,2]
 * 输出：[2,1]
 *
 * 示例 3：
 *
 * 输入：head = []
 * 输出：[]
 *
 * 提示：
 *
 * - 链表中节点的数目范围是 [0, 5000]
 * - -5000 <= Node.val <= 5000
 *
 * 进阶：链表可以选用迭代或递归方式完成反转。你能否用两种方法解决这道题？
 */

public class G013_L206_Solution {

    public static class ListNode {
        int val;
        ListNode next;
        ListNode() {}
        ListNode(int val) { this.val = val; }
        ListNode(int val, ListNode next) { this.val = val; this.next = next; }
    }

    public ListNode reverseList(ListNode head) {
        return null;
    }

    private static ListNode buildList(int... vals) {
        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;
        for (int v : vals) { cur.next = new ListNode(v); cur = cur.next; }
        return dummy.next;
    }

    public static void main(String[] args) {
        G013_L206_Solution obj = new G013_L206_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        ListNode head = buildList(new int[]{1,2,3,4,5});
        System.out.println("reverseList = " + obj.reverseList(head));
    }
}
