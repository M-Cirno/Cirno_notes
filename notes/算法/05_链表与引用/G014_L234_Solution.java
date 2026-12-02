/*
 * G014 | 234. 回文链表 | 简单 | 力扣 Hot 100 · LeetCode 234 · 官方分类「链表」
 * https://leetcode.cn/problems/palindrome-linked-list/
 *
 * 给你一个单链表的头节点 head ，请你判断该链表是否为回文链表。如果是，返回 true ；否则，返回 false 。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/03/03/pal1linked-list.jpg
 *
 * 输入：head = [1,2,2,1]
 * 输出：true
 *
 * 示例 2：
 *
 * 配图：https://assets.leetcode.com/uploads/2021/03/03/pal2linked-list.jpg
 *
 * 输入：head = [1,2]
 * 输出：false
 *
 * 提示：
 *
 * - 链表中节点数目在范围[1, 10^5] 内
 * - 0 <= Node.val <= 9
 *
 * 进阶：你能否用 O(n) 时间复杂度和 O(1) 空间复杂度解决此题？
 */

public class G014_L234_Solution {

    public static class ListNode {
        int val;
        ListNode next;
        ListNode() {}
        ListNode(int val) { this.val = val; }
        ListNode(int val, ListNode next) { this.val = val; this.next = next; }
    }

    public boolean isPalindrome(ListNode head) {
        return false;
    }

    private static ListNode buildList(int... vals) {
        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;
        for (int v : vals) { cur.next = new ListNode(v); cur = cur.next; }
        return dummy.next;
    }

    public static void main(String[] args) {
        G014_L234_Solution obj = new G014_L234_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        ListNode head = buildList(new int[]{1,2,2,1});
        System.out.println("isPalindrome = " + obj.isPalindrome(head));
    }
}
