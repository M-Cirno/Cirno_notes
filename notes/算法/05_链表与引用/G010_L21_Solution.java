/*
 * G010 | 21. 合并两个有序链表 | 简单 | 力扣 Hot 100 · LeetCode 21 · 官方分类「链表」
 * https://leetcode.cn/problems/merge-two-sorted-lists/
 *
 * 将两个升序链表合并为一个新的 升序 链表并返回。新链表是通过拼接给定的两个链表的所有节点组成的。
 *
 * 示例 1：
 *
 * 配图：https://assets.leetcode.com/uploads/2020/10/03/merge_ex1.jpg
 *
 * 输入：l1 = [1,2,4], l2 = [1,3,4]
 * 输出：[1,1,2,3,4,4]
 *
 * 示例 2：
 *
 * 输入：l1 = [], l2 = []
 * 输出：[]
 *
 * 示例 3：
 *
 * 输入：l1 = [], l2 = [0]
 * 输出：[0]
 *
 * 提示：
 *
 * - 两个链表的节点数目范围是 [0, 50]
 * - -100 <= Node.val <= 100
 * - l1 和 l2 均按 非递减顺序 排列
 */

public class G010_L21_Solution {

    public static class ListNode {
        int val;
        ListNode next;
        ListNode() {}
        ListNode(int val) { this.val = val; }
        ListNode(int val, ListNode next) { this.val = val; this.next = next; }
    }

    public ListNode mergeTwoLists(ListNode list1, ListNode list2) {
        return null;
    }

    private static ListNode buildList(int... vals) {
        ListNode dummy = new ListNode(0);
        ListNode cur = dummy;
        for (int v : vals) { cur.next = new ListNode(v); cur = cur.next; }
        return dummy.next;
    }

    public static void main(String[] args) {
        G010_L21_Solution obj = new G010_L21_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        ListNode list1 = buildList(new int[]{1,2,4});
        ListNode list2 = buildList(new int[]{1,3,4});
        System.out.println("mergeTwoLists = " + obj.mergeTwoLists(list1, list2));
    }
}
