"""
关键词匹配工具 - 支持 AND/OR/NOT 逻辑
版本: v1.0
"""
import re
from typing import List, Dict, Optional


class KeywordMatcher:
    """
    关键词匹配器
    
    支持两种模式:
    1. simple: 简单OR逻辑（包含任一关键词即匹配）
    2. advanced: 高级逻辑（AND + OR + NOT 组合）
    """
    
    def __init__(self, strategy):
        """
        初始化匹配器
        
        Args:
            strategy: 策略对象（ScrapingStrategy实例）
        """
        self.strategy = strategy
        self.logic_type = strategy.keyword_logic_type
        
        if self.logic_type == 'advanced':
            self.must_have = [kw.lower() for kw in (strategy.keyword_must_have or [])]
            self.should_have = [kw.lower() for kw in (strategy.keyword_should_have or [])]
            self.must_not_have = [kw.lower() for kw in (strategy.keyword_must_not_have or [])]
        else:
            self.keywords = [kw.lower() for kw in (strategy.keywords or [])]
    
    def match(self, text: str, title: str = "") -> bool:
        """
        检查文本是否匹配关键词逻辑
        
        Args:
            text: 要匹配的文本内容
            title: 标题（可选，会与内容合并匹配）
        
        Returns:
            bool: 是否匹配
        """
        # 合并标题和内容
        full_text = f"{title} {text}".lower()
        
        if self.logic_type == 'advanced':
            return self._match_advanced(full_text)
        else:
            return self._match_simple(full_text)
    
    def _match_simple(self, text: str) -> bool:
        """
        简单模式：OR 逻辑
        
        规则：包含任一关键词即匹配
        """
        if not self.keywords:
            # 没有关键词限制，全部匹配
            return True
        
        for keyword in self.keywords:
            if keyword in text:
                return True
        
        return False
    
    def _match_advanced(self, text: str) -> bool:
        """
        高级模式：AND + OR + NOT 组合逻辑
        
        规则：
        1. must_not_have (NOT): 包含任一排除词 → 不匹配
        2. must_have (AND): 必须包含所有必需词 → 否则不匹配
        3. should_have (OR): 至少包含一个可选词 → 否则不匹配
        """
        
        # ==================== 第一步：检查排除词 (NOT) ====================
        # 优先级最高，只要包含就立即返回 False
        if self.must_not_have:
            for keyword in self.must_not_have:
                if keyword in text:
                    print(f"   ❌ 匹配失败：包含排除词 '{keyword}'")
                    return False
        
        # ==================== 第二步：检查必需词 (AND) ====================
        # 所有必需词都必须出现
        if self.must_have:
            for keyword in self.must_have:
                if keyword not in text:
                    print(f"   ❌ 匹配失败：缺少必需词 '{keyword}'")
                    return False
            print(f"   ✅ 必需词检查通过：{self.must_have}")
        
        # ==================== 第三步：检查可选词 (OR) ====================
        # 至少包含一个即可
        if self.should_have:
            has_any = False
            matched_keywords = []
            
            for keyword in self.should_have:
                if keyword in text:
                    has_any = True
                    matched_keywords.append(keyword)
            
            if not has_any:
                print(f"   ❌ 匹配失败：不包含任何可选词 {self.should_have}")
                return False
            
            print(f"   ✅ 可选词检查通过：匹配了 {matched_keywords}")
        
        # ==================== 所有检查通过 ====================
        print(f"   ✅ 关键词匹配成功")
        return True
    
    def explain_logic(self) -> str:
        """
        解释当前的匹配逻辑（用于日志和调试）
        
        Returns:
            str: 逻辑说明
        """
        if self.logic_type == 'simple':
            if not self.keywords:
                return "无关键词限制（匹配所有内容）"
            return f"OR逻辑：包含任一关键词即可 {self.keywords}"
        
        parts = []
        
        if self.must_not_have:
            parts.append(f"NOT ({', '.join(self.must_not_have)})")
        
        if self.must_have:
            parts.append(f"AND ({', '.join(self.must_have)})")
        
        if self.should_have:
            parts.append(f"OR ({', '.join(self.should_have)})")
        
        if not parts:
            return "无关键词限制（匹配所有内容）"
        
        return " + ".join(parts)
    
    def get_match_stats(self, text: str, title: str = "") -> Dict:
        """
        获取匹配统计信息（用于调试和分析）
        
        Returns:
            dict: 匹配统计
        """
        full_text = f"{title} {text}".lower()
        
        stats = {
            'matched': self.match(text, title),
            'logic_type': self.logic_type,
            'logic_explanation': self.explain_logic()
        }
        
        if self.logic_type == 'advanced':
            stats.update({
                'must_have_keywords': self.must_have,
                'must_have_matched': [kw for kw in self.must_have if kw in full_text],
                'should_have_keywords': self.should_have,
                'should_have_matched': [kw for kw in self.should_have if kw in full_text],
                'must_not_have_keywords': self.must_not_have,
                'must_not_have_found': [kw for kw in self.must_not_have if kw in full_text]
            })
        else:
            stats.update({
                'keywords': self.keywords,
                'matched_keywords': [kw for kw in self.keywords if kw in full_text]
            })
        
        return stats


# ==================== 辅助函数 ====================

def match_keywords(text: str, strategy, title: str = "") -> bool:
    """
    便捷函数：检查文本是否匹配策略的关键词
    
    Args:
        text: 文本内容
        strategy: 策略对象
        title: 标题（可选）
    
    Returns:
        bool: 是否匹配
    """
    matcher = KeywordMatcher(strategy)
    return matcher.match(text, title)


def explain_keyword_logic(strategy) -> str:
    """
    便捷函数：解释策略的关键词逻辑
    
    Args:
        strategy: 策略对象
    
    Returns:
        str: 逻辑说明
    """
    matcher = KeywordMatcher(strategy)
    return matcher.explain_logic()


# ==================== 测试代码 ====================

def test_keyword_matcher():
    """测试关键词匹配器"""
    
    print("="*60)
    print("关键词匹配器测试")
    print("="*60)
    
    # 创建模拟策略对象
    class MockStrategy:
        def __init__(self, logic_type, **kwargs):
            self.keyword_logic_type = logic_type
            self.keywords = kwargs.get('keywords', [])
            self.keyword_must_have = kwargs.get('must_have', [])
            self.keyword_should_have = kwargs.get('should_have', [])
            self.keyword_must_not_have = kwargs.get('must_not_have', [])
    
    # 测试1: 简单模式
    print("\n【测试1】简单模式 - OR逻辑")
    strategy1 = MockStrategy('simple', keywords=['python', 'django', 'flask'])
    matcher1 = KeywordMatcher(strategy1)
    
    test_texts = [
        "I love Python programming",
        "Building web apps with Django",
        "JavaScript is great",
        "Learning Flask framework"
    ]
    
    for text in test_texts:
        result = matcher1.match(text)
        print(f"   {'✅' if result else '❌'} '{text}' - {result}")
    
    # 测试2: 高级模式 - AND
    print("\n【测试2】高级模式 - AND逻辑")
    strategy2 = MockStrategy(
        'advanced',
        must_have=['python', 'web'],
        should_have=[],
        must_not_have=[]
    )
    matcher2 = KeywordMatcher(strategy2)
    
    test_texts2 = [
        "Python web development tutorial",  # 应该匹配
        "Python programming basics",        # 不匹配（缺少web）
        "Web design with CSS",              # 不匹配（缺少python）
        "Building web apps with Python"     # 应该匹配
    ]
    
    for text in test_texts2:
        result = matcher2.match(text)
        print(f"   {'✅' if result else '❌'} '{text}' - {result}")
    
    # 测试3: 高级模式 - AND + OR + NOT
    print("\n【测试3】高级模式 - 完整逻辑")
    strategy3 = MockStrategy(
        'advanced',
        must_have=['python'],               # 必须有python
        should_have=['django', 'flask'],    # 必须有django或flask
        must_not_have=['job', 'hiring']     # 不能有job或hiring
    )
    matcher3 = KeywordMatcher(strategy3)
    print(f"   逻辑说明：{matcher3.explain_logic()}")
    
    test_texts3 = [
        "Python Django tutorial",                    # ✅ 应该匹配
        "Python Flask web app",                      # ✅ 应该匹配
        "Python programming",                        # ❌ 不匹配（缺少django/flask）
        "Django tutorial",                           # ❌ 不匹配（缺少python）
        "Python Django developer job",               # ❌ 不匹配（包含job）
        "We are hiring Python Django developers"    # ❌ 不匹配（包含hiring）
    ]
    
    for text in test_texts3:
        print(f"\n   测试文本：{text}")
        result = matcher3.match(text)
        print(f"   结果：{'✅ 匹配' if result else '❌ 不匹配'}")
    
    print("\n" + "="*60)
    print("测试完成")
    print("="*60)


if __name__ == "__main__":
    test_keyword_matcher()
