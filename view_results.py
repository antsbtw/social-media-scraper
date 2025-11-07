from database.models import RedditPost, SessionLocal

session = SessionLocal()
posts = session.query(RedditPost).order_by(RedditPost.scraped_at.desc()).all()

print("\n" + "="*80)
print(f"📊 数据库中的 Reddit 帖子（共 {len(posts)} 条）")
print("="*80)

for i, post in enumerate(posts, 1):
    print(f"\n{i}. 【{post.subreddit}】{post.title}")
    print(f"   作者：{post.author}")
    print(f"   👍 {post.upvotes} 赞 | 💬 {post.comments_count} 评论")
    print(f"   🔗 {post.url}")
    if post.content and len(post.content) > 0:
        print(f"   📄 内容：{post.content[:100]}...")
    print(f"   🕐 爬取时间：{post.scraped_at.strftime('%Y-%m-%d %H:%M:%S')}")

print("\n" + "="*80)

session.close()
