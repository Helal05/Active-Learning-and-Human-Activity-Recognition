import 'package:flutter/material.dart';
import 'package:lucide_icons/lucide_icons.dart';
import 'logout_dialog.dart';

class AppHeader extends StatefulWidget implements PreferredSizeWidget {
  final VoidCallback onThemeToggle;
  
  const AppHeader({super.key, required this.onThemeToggle});

  @override
  State<AppHeader> createState() => _AppHeaderState();
  
  @override
  Size get preferredSize => const Size.fromHeight(85);
}

class _AppHeaderState extends State<AppHeader> {
  // Notifications state
  final List<Map<String, dynamic>> _notifications = [
    {'title': 'New worker added to Safety team', 'time': '5 min ago', 'isRead': false},
    {'title': 'Model confidence improved to 92%', 'time': '1 hour ago', 'isRead': false},
    {'title': 'Training cycle #42 completed', 'time': '2 hours ago', 'isRead': false},
  ];

  int get _unreadCount => _notifications.where((n) => !n['isRead']).length;

  void _markAsRead(int index) {
    setState(() {
      _notifications[index]['isRead'] = true;
    });
  }

  void _markAllAsRead() {
    setState(() {
      for (var notification in _notifications) {
        notification['isRead'] = true;
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final textColor = isDark ? Colors.white : const Color(0xFF212121);
    
    return PreferredSize(
      preferredSize: const Size.fromHeight(85),
      child: Container(
        margin: const EdgeInsets.fromLTRB(16, 16, 16, 0),
        decoration: BoxDecoration(
          color: Theme.of(context).cardColor,
          borderRadius: BorderRadius.circular(16),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withValues(alpha: isDark ? 0.3 : 0.04),
              blurRadius: 8,
              offset: const Offset(0, 2),
            ),
          ],
        ),
        child: Padding(
          padding: const EdgeInsets.symmetric(horizontal: 28, vertical: 16),
          child: Row(
            children: [
              // Logo
              Container(
                padding: const EdgeInsets.all(10),
                decoration: BoxDecoration(
                  color: const Color(0xFF2196F3).withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: const Icon(
                  LucideIcons.activity,
                  color: Color(0xFF2196F3),
                  size: 22,
                ),
              ),
              const SizedBox(width: 14),
              Text(
                'ActiveLearn',
                style: TextStyle(
                  fontSize: 20,
                  fontWeight: FontWeight.w700,
                  letterSpacing: -0.3,
                  color: textColor,
                ),
              ),
              const SizedBox(width: 40),
              // Search
              Container(
                width: 380,
                height: 44,
                decoration: BoxDecoration(
                  color: isDark ? Colors.grey.shade800 : const Color(0xFFF5F5F5),
                  borderRadius: BorderRadius.circular(10),
                ),
                child: Row(
                  children: [
                    Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 12),
                      child: Icon(
                        LucideIcons.search,
                        size: 18,
                        color: Colors.grey.shade500,
                      ),
                    ),
                    Expanded(
                      child: TextField(
                        decoration: InputDecoration(
                          hintText: 'Search...',
                          hintStyle: TextStyle(
                            color: Colors.grey.shade500,
                            fontSize: 14,
                          ),
                          border: InputBorder.none,
                          contentPadding: EdgeInsets.zero,
                          isDense: true,
                        ),
                        style: TextStyle(fontSize: 14, color: textColor),
                      ),
                    ),
                  ],
                ),
              ),
              const Spacer(),
              // Dark/Light Mode Toggle
              IconButton(
                icon: Icon(
                  isDark ? LucideIcons.sun : LucideIcons.moon,
                  size: 20,
                  color: isDark ? Colors.grey.shade400 : Colors.grey.shade600,
                ),
                onPressed: widget.onThemeToggle,
                splashRadius: 22,
                tooltip: isDark ? 'Light Mode' : 'Dark Mode',
                padding: const EdgeInsets.all(10),
              ),
              const SizedBox(width: 8),
              // Notifications with dropdown
              PopupMenuButton<String>(
                offset: const Offset(0, 50),
                color: Theme.of(context).cardColor,
                elevation: 8,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
                itemBuilder: (context) => [
                  PopupMenuItem(
                    enabled: false,
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Text(
                          'Notifications',
                          style: TextStyle(
                            fontWeight: FontWeight.w700,
                            fontSize: 16,
                            color: textColor,
                          ),
                        ),
                        if (_unreadCount > 0)
                          InkWell(
                            onTap: () {
                              Navigator.pop(context);
                              _markAllAsRead();
                            },
                            child: Container(
                              padding: const EdgeInsets.all(4),
                              decoration: BoxDecoration(
                                color: Colors.green.withValues(alpha: 0.1),
                                borderRadius: BorderRadius.circular(4),
                              ),
                              child: const Icon(
                                Icons.done_all,
                                size: 16,
                                color: Colors.green,
                              ),
                            ),
                          ),
                      ],
                    ),
                  ),
                  const PopupMenuDivider(),
                  ..._notifications.asMap().entries.map((entry) {
                    final index = entry.key;
                    final notification = entry.value;
                    return _buildNotificationItem(
                      notification['title'],
                      notification['time'],
                      notification['isRead'],
                      index,
                    );
                  }).toList(),
                  const PopupMenuDivider(),
                  PopupMenuItem(
                    value: 'view_all',
                    child: Center(
                      child: Text(
                        'View All',
                        style: TextStyle(
                          color: const Color(0xFF2196F3),
                          fontWeight: FontWeight.w600,
                          fontSize: 14,
                        ),
                      ),
                    ),
                  ),
                ],
                onSelected: (value) {
                  if (value == 'view_all') {
                    ScaffoldMessenger.of(context).showSnackBar(
                      const SnackBar(
                        content: Text('View all notifications'),
                        duration: Duration(seconds: 1),
                      ),
                    );
                  } else if (value != null && value.startsWith('notif_')) {
                    final index = int.parse(value.split('_')[1]);
                    _markAsRead(index);
                  }
                },
                child: Stack(
                  clipBehavior: Clip.none,
                  children: [
                    IconButton(
                      icon: Icon(
                        LucideIcons.bell,
                        size: 20,
                        color: isDark ? Colors.grey.shade400 : Colors.grey.shade600,
                      ),
                      onPressed: null,
                      splashRadius: 22,
                      tooltip: 'Notifications',
                      padding: const EdgeInsets.all(10),
                    ),
                    if (_unreadCount > 0)
                      Positioned(
                        right: 8,
                        top: 8,
                        child: Container(
                          padding: const EdgeInsets.all(2),
                          decoration: const BoxDecoration(
                            color: Color(0xFFFF5252),
                            shape: BoxShape.circle,
                          ),
                          constraints: const BoxConstraints(
                            minWidth: 14,
                            minHeight: 14,
                          ),
                          child: Text(
                            '$_unreadCount',
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 9,
                              fontWeight: FontWeight.bold,
                            ),
                            textAlign: TextAlign.center,
                          ),
                        ),
                      ),
                  ],
                ),
              ),
              const SizedBox(width: 16),
              // User
              PopupMenuButton<String>(
                offset: const Offset(0, 50),
                color: Theme.of(context).cardColor,
                elevation: 8,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(12),
                ),
                itemBuilder: (context) => [
                  PopupMenuItem(
                    value: 'profile',
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    child: Row(
                      children: [
                        Icon(LucideIcons.user, size: 16, color: textColor),
                        const SizedBox(width: 12),
                        Text('Profile', style: TextStyle(fontSize: 14, color: textColor)),
                      ],
                    ),
                  ),
                  PopupMenuItem(
                    value: 'settings',
                    padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    child: Row(
                      children: [
                        Icon(LucideIcons.settings, size: 16, color: textColor),
                        const SizedBox(width: 12),
                        Text('Settings', style: TextStyle(fontSize: 14, color: textColor)),
                      ],
                    ),
                  ),
                  const PopupMenuDivider(),
                  const PopupMenuItem(
                    value: 'logout',
                    padding: EdgeInsets.symmetric(horizontal: 16, vertical: 12),
                    child: Row(
                      children: [
                        Icon(LucideIcons.logOut, size: 16, color: Colors.red),
                        SizedBox(width: 12),
                        Text('Logout', style: TextStyle(color: Colors.red, fontSize: 14)),
                      ],
                    ),
                  ),
                ],
                onSelected: (value) {
                  switch (value) {
                    case 'profile':
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(
                          content: Text('Profile clicked'),
                          duration: Duration(seconds: 1),
                        ),
                      );
                      break;
                    case 'settings':
                      ScaffoldMessenger.of(context).showSnackBar(
                        const SnackBar(
                          content: Text('Settings clicked'),
                          duration: Duration(seconds: 1),
                        ),
                      );
                      break;
                    case 'logout':
                      showDialog(
                        context: context,
                        builder: (context) => const LogoutDialog(username: "Admin"),
                      );
                      break;
                  }
                },
                child: Container(
                  padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                  child: Row(
                    children: [
                      const CircleAvatar(
                        radius: 18,
                        backgroundColor: Color(0xFF2196F3),
                        child: Text(
                          'A',
                          style: TextStyle(
                            color: Colors.white,
                            fontSize: 15,
                            fontWeight: FontWeight.w600,
                          ),
                        ),
                      ),
                      const SizedBox(width: 10),
                      Text(
                        'Admin',
                        style: TextStyle(
                          fontSize: 15,
                          fontWeight: FontWeight.w600,
                          color: textColor,
                        ),
                      ),
                      const SizedBox(width: 6),
                      Icon(
                        Icons.keyboard_arrow_down,
                        size: 18,
                        color: isDark ? Colors.grey.shade400 : Colors.grey.shade600,
                      ),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  PopupMenuItem<String> _buildNotificationItem(String title, String time, bool isRead, int index) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    final textColor = isDark ? Colors.white : const Color(0xFF212121);
    
    return PopupMenuItem(
      value: 'notif_$index',
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Icon(
            isRead ? Icons.check_circle : Icons.circle_outlined,
            size: 16,
            color: isRead ? Colors.green : Colors.grey.shade400,
          ),
          const SizedBox(width: 12),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  title,
                  style: TextStyle(
                    fontSize: 13,
                    fontWeight: isRead ? FontWeight.normal : FontWeight.w600,
                    color: textColor,
                  ),
                ),
                const SizedBox(height: 4),
                Text(
                  time,
                  style: TextStyle(
                    fontSize: 11,
                    color: Colors.grey.shade500,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
