#!/usr/bin/env python3
"""
专门测试基于内容的推荐系统

这个测试验证推荐系统的各个组件：
1. 特征提取和向量化
2. 相似度计算
3. 基于活动的推荐
4. 基于用户偏好的推荐
"""

import requests
import json
import time

class RecommendationSystemTester:
    def __init__(self, base_url='http://localhost:8000'):
        self.base_url = base_url
        self.session = requests.Session()
        self.access_token = None
        
    def setup_auth(self):
        """设置认证以进行个性化测试"""
        # 注册测试用户
        test_user_data = {
            'username': f'rec_test_{int(time.time())}',
            'email': f'rec_test_{int(time.time())}@example.com',
            'password': 'TestPassword123!',
            'first_name': 'Recommendation',
            'last_name': 'Tester'
        }
        
        response = self.session.post(f"{self.base_url}/api/users/register/", json=test_user_data)
        
        if response.status_code != 201:
            print(f"❌ 注册失败: {response.status_code}")
            return False
            
        # 登录获取令牌
        login_data = {
            'email': test_user_data['email'],
            'password': test_user_data['password']
        }
        
        response = self.session.post(f"{self.base_url}/api/users/token/", json=login_data)
        
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data['access']
            self.session.headers.update({'Authorization': f'Bearer {self.access_token}'})
            print("✓ 认证设置成功")
            return True
        else:
            print(f"❌ 登录失败: {response.status_code}")
            return False
    
    def test_activity_recommendations(self):
        """测试基于特定活动的推荐"""
        print("\n=== 测试基于活动的推荐系统 ===")
        
        # 获取所有活动
        response = self.session.get(f"{self.base_url}/api/activities/")
        if response.status_code != 200:
            print("❌ 无法获取活动列表")
            return False
            
        activities = response.json()
        if not activities:
            print("❌ 活动列表为空")
            return False
            
        print(f"✓ 获取到 {len(activities)} 个活动")
        
        # 测试几个不同类型的活动
        test_activities = activities[:5]  # 测试前5个活动
        
        for activity in test_activities:
            activity_id = activity['id']
            activity_type = activity.get('activity_type', 'Unknown')
            title = activity.get('title', 'Unknown')
            
            print(f"\n测试活动: {title} (ID: {activity_id}, 类型: {activity_type})")
            
            # 获取推荐
            response = self.session.get(f"{self.base_url}/api/activities/{activity_id}/recommendations/")
            
            if response.status_code == 200:
                recommendations = response.json()
                print(f"✓ 获得 {len(recommendations)} 个推荐")
                
                # 检查推荐质量
                self.analyze_recommendation_quality(activity, recommendations)
            else:
                print(f"❌ 推荐获取失败: {response.status_code}")
                
        return True
    
    def analyze_recommendation_quality(self, original_activity, recommendations):
        """分析推荐质量"""
        if not recommendations:
            print("  ⚠ 没有推荐结果")
            return
            
        original_types = set()
        if original_activity.get('activity_type'):
            original_types.update(t.strip().lower() for t in original_activity['activity_type'].split('•'))
        
        similar_count = 0
        price_similar_count = 0
        location_similar_count = 0
        
        for rec in recommendations:
            # 检查类型相似度
            rec_types = set()
            if rec.get('activity_type'):
                rec_types.update(t.strip().lower() for t in rec['activity_type'].split('•'))
                
            if original_types & rec_types:  # 有共同类型
                similar_count += 1
                
            # 检查价格相似度（简单检查）
            orig_price = original_activity.get('price', '').lower()
            rec_price = rec.get('price', '').lower()
            
            if ('free' in orig_price and 'free' in rec_price) or \
               ('£' in orig_price and '£' in rec_price):
                price_similar_count += 1
                
            # 检查位置相似度
            if original_activity.get('location') == rec.get('location'):
                location_similar_count += 1
        
        print(f"  - 类型相似推荐: {similar_count}/{len(recommendations)} ({similar_count/len(recommendations)*100:.1f}%)")
        print(f"  - 价格相似推荐: {price_similar_count}/{len(recommendations)} ({price_similar_count/len(recommendations)*100:.1f}%)")
        print(f"  - 位置相似推荐: {location_similar_count}/{len(recommendations)} ({location_similar_count/len(recommendations)*100:.1f}%)")
        
        # 显示一些推荐示例
        print("  推荐示例:")
        for i, rec in enumerate(recommendations[:3]):
            print(f"    {i+1}. {rec.get('title', 'Unknown')} - {rec.get('activity_type', 'Unknown')}")
    
    def test_personalized_recommendations(self):
        """测试个性化推荐"""
        print("\n=== 测试个性化推荐系统 ===")
        
        if not self.access_token:
            print("❌ 需要认证令牌进行个性化测试")
            return False
            
        # 获取活动列表用于模拟用户交互
        response = self.session.get(f"{self.base_url}/api/activities/")
        if response.status_code != 200:
            print("❌ 无法获取活动列表")
            return False
            
        activities = response.json()
        
        # 模拟用户喜欢一些特定类型的活动
        target_types = ['escape', 'museum', 'climbing']
        liked_activities = []
        
        for activity in activities:
            activity_type = activity.get('activity_type', '').lower()
            if any(t in activity_type for t in target_types):
                liked_activities.append(activity)
                if len(liked_activities) >= 3:  # 喜欢3个活动
                    break
        
        print(f"模拟用户喜欢 {len(liked_activities)} 个活动")
        
        # 点赞这些活动
        for activity in liked_activities:
            response = self.session.post(f"{self.base_url}/api/activities/{activity['id']}/like/")
            if response.status_code == 200:
                print(f"✓ 点赞活动: {activity.get('title', 'Unknown')}")
            else:
                print(f"❌ 点赞失败: {activity['id']}")
        
        # 获取个性化推荐
        print("\n获取个性化推荐...")
        response = self.session.get(f"{self.base_url}/api/activities/personalized/")
        
        if response.status_code == 200:
            personalized_recs = response.json()
            print(f"✓ 获得 {len(personalized_recs)} 个个性化推荐")
            
            # 分析个性化推荐质量
            self.analyze_personalized_quality(liked_activities, personalized_recs, target_types)
            return True
        else:
            print(f"❌ 个性化推荐获取失败: {response.status_code}")
            print(f"响应: {response.text}")
            return False
    
    def analyze_personalized_quality(self, liked_activities, recommendations, target_types):
        """分析个性化推荐质量"""
        if not recommendations:
            print("  ⚠ 没有个性化推荐结果")
            return
            
        # 统计推荐中包含目标类型的数量
        matching_count = 0
        
        print("\n个性化推荐分析:")
        print("推荐的活动:")
        
        for i, rec in enumerate(recommendations):
            activity_type = rec.get('activity_type', '').lower()
            title = rec.get('title', 'Unknown')
            
            # 检查是否匹配用户偏好
            matches = any(t in activity_type for t in target_types)
            if matches:
                matching_count += 1
                
            print(f"  {i+1}. {title}")
            print(f"     类型: {rec.get('activity_type', 'Unknown')}")
            print(f"     匹配偏好: {'✓' if matches else '✗'}")
            
        print(f"\n个性化推荐质量:")
        print(f"- 匹配用户偏好: {matching_count}/{len(recommendations)} ({matching_count/len(recommendations)*100:.1f}%)")
    
    def test_questionnaire_based_recommendations(self):
        """测试基于问卷的推荐"""
        print("\n=== 测试基于问卷的推荐系统 ===")
        
        if not self.access_token:
            print("❌ 需要认证令牌进行问卷测试")
            return False
            
        # 获取问卷问题
        response = self.session.get(f"{self.base_url}/api/users/questionnaire/")
        if response.status_code != 200:
            print("❌ 无法获取问卷问题")
            return False
            
        questions = response.json()
        print(f"✓ 获取到 {len(questions)} 个问卷问题")
        
        # 提交有针对性的问卷答案
        test_answers = []
        for question in questions[:5]:  # 回答前5个问题
            q_text = question['question_text'].lower()
            
            # 根据问题类型给出相关答案
            if 'activities do you enjoy' in q_text:
                answer = ['Outdoor Adventures', 'Arts & Culture']
            elif 'activity types interest you' in q_text:
                answer = ['Museums & Cultural Sites', 'Escape Games']
            elif 'important' in q_text:
                answer = ['Educational value', 'Cultural experience']
            else:
                answer = 'Test answer for recommendation analysis'
                
            test_answers.append({
                'question_id': question['id'],
                'answer': answer
            })
        
        # 提交问卷答案
        response = self.session.post(
            f"{self.base_url}/api/users/questionnaire/submit_answers/",
            json={'answers': test_answers}
        )
        
        if response.status_code == 201:
            result = response.json()
            print(f"✓ 问卷提交成功，保存了 {result.get('answers_saved', 0)} 个答案")
            
            # 提取的兴趣数量
            interests_count = result.get('interests_extracted', 0)
            print(f"✓ 提取了 {interests_count} 个兴趣偏好")
            
            return True
        else:
            print(f"❌ 问卷提交失败: {response.status_code}")
            return False
    
    def test_recommendation_consistency(self):
        """测试推荐一致性"""
        print("\n=== 测试推荐一致性 ===")
        
        # 获取第一个活动
        response = self.session.get(f"{self.base_url}/api/activities/")
        if response.status_code != 200:
            return False
            
        activities = response.json()
        if not activities:
            return False
            
        test_activity_id = activities[0]['id']
        
        # 多次请求同一个推荐，检查一致性
        print(f"测试活动 ID {test_activity_id} 的推荐一致性...")
        
        recommendations_sets = []
        for i in range(3):
            response = self.session.get(f"{self.base_url}/api/activities/{test_activity_id}/recommendations/")
            if response.status_code == 200:
                recs = response.json()
                rec_ids = [r['id'] for r in recs]
                recommendations_sets.append(rec_ids)
            time.sleep(1)  # 避免过快请求
        
        if len(recommendations_sets) >= 2:
            # 检查前两次请求的一致性
            consistency_score = len(set(recommendations_sets[0]) & set(recommendations_sets[1])) / len(recommendations_sets[0])
            print(f"✓ 推荐一致性: {consistency_score*100:.1f}% (连续两次请求)")
            
            if consistency_score >= 0.8:
                print("✓ 推荐系统表现稳定")
            else:
                print("⚠ 推荐结果存在较大变化")
                
        return True
    
    def run_all_tests(self):
        """运行所有推荐系统测试"""
        print("🧪 基于内容的推荐系统测试")
        print("=" * 50)
        
        # 设置认证
        if not self.setup_auth():
            print("❌ 认证设置失败，跳过需要认证的测试")
        
        # 运行各项测试
        tests = [
            ("基于活动的推荐", self.test_activity_recommendations),
            ("推荐一致性", self.test_recommendation_consistency),
            ("基于问卷的推荐", self.test_questionnaire_based_recommendations),
            ("个性化推荐", self.test_personalized_recommendations),
        ]
        
        results = []
        for test_name, test_func in tests:
            print(f"\n{'='*20}")
            print(f"运行测试: {test_name}")
            print(f"{'='*20}")
            
            try:
                result = test_func()
                results.append((test_name, result))
                if result:
                    print(f"✅ {test_name} - 通过")
                else:
                    print(f"❌ {test_name} - 失败")
            except Exception as e:
                print(f"❌ {test_name} - 错误: {str(e)}")
                results.append((test_name, False))
        
        # 总结
        print(f"\n{'='*50}")
        print("📊 测试总结")
        print(f"{'='*50}")
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✅ 通过" if result else "❌ 失败"
            print(f"{test_name}: {status}")
        
        print(f"\n总体结果: {passed}/{total} 测试通过 ({passed/total*100:.1f}%)")
        
        if passed == total:
            print("🎉 推荐系统完全正常工作！")
        elif passed >= total * 0.5:
            print("⚠ 推荐系统基本正常，但有一些问题需要关注")
        else:
            print("❌ 推荐系统存在严重问题")
        
        return passed == total


def main():
    tester = RecommendationSystemTester()
    success = tester.run_all_tests()
    return success

if __name__ == "__main__":
    main()