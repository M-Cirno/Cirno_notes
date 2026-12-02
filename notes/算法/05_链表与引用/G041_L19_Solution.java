/*
 * G041 | 19. 删除链表的倒数第 N 个结点 | 中等 | 力扣 Hot 100 · LeetCode 19 · 官方分类「链表」
 * https://leetcode.cn/problems/remove-nth-node-from-end-of-list/
 *
 * 给你一个链表，删除链表的倒数第 n 个结点，并且返回链表的头结点。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/10/03/remove_ex1.jpg
 *
 * 输入：head = [1,2,3,4,5], n = 2
 * 输出：[1,2,3,5]
 *
 * 示例 2：
 *
 * 输入：head = [1], n = 1
 * 输出：[]
 *
 * 示例 3：
 *
 * 输入：head = [1,2], n = 1
 * 输出：[1]
 *
 * 提示：
 *
 * - 链表中结点的数目为 sz
 * - 1 <= sz <= 30
 * - 0 <= Node.val <= 100
 * - 1 <= n <= sz
 *
 * 进阶：你能尝试使用一趟扫描实现吗？
 */

public class G041_L19_Solution {

    public static class ListNode {
        int val;
        ListNode next;
        ListNode() {}
        ListNode(int val) { this.val = val; }
        ListNode(int val, ListNode next) { this.val = val; this.next = next; }
    }

    public ListNode removeNthFromEnd(ListNode head, int n) {
        return null;
    }

    private static ListNode buildList(int... vals) {
        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;
        for (int v : vals) { cur.next = new ListNode(v); cur = cur.next; }
        return dummy.next;
    }

    public static void main(String[] args) {
        G041_L19_Solution obj = new G041_L19_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        ListNode head = buildList(new int[]{1,2,3,4,5});
        int n = 2;
        System.out.println("removeNthFromEnd = " + obj.removeNthFromEnd(head, n));
    }
}
