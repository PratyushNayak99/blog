from django.shortcuts import render

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from blog.models import BlogPost  # adjust if your blog app is named differently
from django.contrib.auth import get_user_model

User = get_user_model()


def super_terminal_view(request):
    if not request.user.is_superuser:
        return render(request, "superpanel/forbidden.html")

    output = ""
    if request.method == "POST":
        command = request.POST.get("command", "").strip()
        output = handle_command(command)

    return render(request, "superpanel/terminal.html", {"output": output})

def handle_command(command):
    args = command.strip().split()
    if not args:
        return "⚠️ No command entered."

    cmd = args[0].lower()

    # ========== BLOG COMMANDS ==========
    if cmd == "approve_blog" and len(args) == 2:
        try:
            blog_id = int(args[1])
            blog = BlogPost.objects.get(id=blog_id)
            blog.is_approved = True
            blog.save()
            return f"✅ Blog '{blog.title}' (ID: {blog_id}) approved."
        except BlogPost.DoesNotExist:
            return "❌ Blog not found."

    elif cmd == "delete_blog" and len(args) == 2:
        try:
            blog_id = int(args[1])
            blog = BlogPost.objects.get(id=blog_id)
            title = blog.title
            blog.delete()
            return f"🗑️ Blog '{title}' (ID: {blog_id}) deleted."
        except BlogPost.DoesNotExist:
            return "❌ Blog not found."

    elif cmd == "list_blogs":
        blogs = BlogPost.objects.all().order_by('-created_at')[:10]
        if not blogs:
            return "📭 No blogs found."
        return "\n".join([f"{b.id}: {b.title} (approved: {b.is_approved})" for b in blogs])

    elif cmd == "list_unapproved":
        blogs = BlogPost.objects.filter(is_approved=False)
        if not blogs:
            return "🎉 All blogs are approved."
        return "\n".join([f"{b.id}: {b.title}" for b in blogs])

    # ========== USER COMMANDS ==========
    elif cmd == "reset_otp" and len(args) == 2:
        user = User.objects.filter(username=args[1]).first()
        if user:
            user.otp_code = None
            user.save()
            return f"🔁 OTP reset for user '{user.username}'"
        return "❌ User not found."

    elif cmd == "make_admin" and len(args) == 2:
        user = User.objects.filter(username=args[1]).first()
        if user:
            user.is_staff = True
            user.save()
            return f"👮 User '{user.username}' is now an admin."
        return "❌ User not found."

    elif cmd == "deactivate_user" and len(args) == 2:
        user = User.objects.filter(username=args[1]).first()
        if user:
            user.is_active = False
            user.save()
            return f"🔒 User '{user.username}' deactivated."
        return "❌ User not found."

    elif cmd == "list_users":
        users = User.objects.all()
        return "\n".join([f"{u.username} (superuser: {u.is_superuser}, admin: {u.is_staff})" for u in users])

    # ========== SYSTEM STATS ==========
    elif cmd == "stats":
        total = BlogPost.objects.count()
        approved = BlogPost.objects.filter(is_approved=True).count()
        unapproved = BlogPost.objects.filter(is_approved=False).count()
        return f"""
📊 Blog Stats:
• Total: {total}
• Approved: {approved}
• Pending: {unapproved}
"""

    # ========== MISC ==========
    elif cmd == "help":
        return """
Available Commands:
- approve_blog <id>           → Approve blog by ID
- delete_blog <id>            → Delete blog post by ID
- list_blogs                  → List recent blogs
- list_unapproved             → List blogs pending approval
- reset_otp <username>        → Reset OTP for an admin
- make_admin <username>       → Promote user to admin
- deactivate_user <username>  → Deactivate user account
- list_users                  → Show all users with roles
- stats                       → Show blog and user stats
- clear                       → Clear output screen
- help                        → Show this help message
"""

    elif cmd == "clear":
        return ""  # Just return empty to clear output in UI

    return "❓ Unknown command. Type `help` for a list of available commands."

