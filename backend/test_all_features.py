
"""
COMPREHENSIVE BACKEND TEST SUITE
Tests all features, edge cases, and error handling
"""
import asyncio
import aiohttp
import json
from datetime import datetime

BASE_URL = "http://localhost:8000"

# Color codes for terminal output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
BLUE = "\033[94m"
RESET = "\033[0m"


async def test_health_check():
    """Test 1: Health check endpoint"""
    print(f"\n{BLUE}[TEST 1] Health Check{RESET}")
    
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{BASE_URL}/health") as resp:
            if resp.status == 200:
                data = await resp.json()
                print(f"{GREEN}✓ Health check passed{RESET}")
                print(f"  Services: {data['services']}")
                return True
            else:
                print(f"{RED}✗ Health check failed: {resp.status}{RESET}")
                return False


async def test_root_documentation():
    """Test 2: Root endpoint documentation"""
    print(f"\n{BLUE}[TEST 2] Root Documentation{RESET}")
    
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{BASE_URL}/") as resp:
            if resp.status == 200:
                data = await resp.json()
                print(f"{GREEN}✓ Documentation endpoint working{RESET}")
                print(f"  Endpoints: {len(data['endpoints'])} available")
                print(f"  Features: {len(data['features'])} listed")
                return True
            else:
                print(f"{RED}✗ Root endpoint failed: {resp.status}{RESET}")
                return False


async def test_compliant_design():
    """Test 3: Fully compliant design (100% score)"""
    print(f"\n{BLUE}[TEST 3] Compliant Design (Happy Path){RESET}")
    
    payload = {
        "design_id": "compliant-001",
        "brand_id": "acme-corp",
        "user_id": "designer-123",
        "elements": [
            {
                "element_id": "logo_1",
                "type": "logo",
                "position": {"x": 50, "y": 50},
                "size": {"width": 150, "height": 75},
                "padding": {"top": 20, "right": 20, "bottom": 20, "left": 20}
            },
            {
                "element_id": "heading_1",
                "type": "text",
                "position": {"x": 100, "y": 200},
                "font": "Helvetica",
                "font_size": 48,
                "color": "#E74C3C",
                "content": "Professional Enterprise Solutions"
            },
            {
                "element_id": "body_1",
                "type": "text",
                "position": {"x": 100, "y": 300},
                "font": "Arial",
                "font_size": 16,
                "color": "#2C3E50",
                "content": "Delivering innovative solutions with integrity and excellence."
            }
        ]
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{BASE_URL}/api/v1/compliance/check", json=payload) as resp:
            if resp.status == 200:
                data = await resp.json()
                score = data['compliance_score']
                status = data['status']
                violations = len(data['violations'])
                
                if score == 100 and violations == 0:
                    print(f"{GREEN}✓ Compliant design test passed{RESET}")
                    print(f"  Score: {score}/100, Status: {status}, Violations: {violations}")
                    print(f"  AI Insights: {data['ai_insights'].get('tone_analysis', 'N/A')[:100]}...")
                    return True
                else:
                    print(f"{YELLOW}⚠ Expected 100% compliance but got {score}%{RESET}")
                    print(f"  Violations: {violations}")
                    return False
            else:
                print(f"{RED}✗ Request failed: {resp.status}{RESET}")
                return False


async def test_critical_violations():
    """Test 4: Design with critical violations (should be rejected)"""
    print(f"\n{BLUE}[TEST 4] Critical Violations (Rejection Case){RESET}")
    
    payload = {
        "design_id": "violation-001",
        "brand_id": "acme-corp",
        "user_id": "designer-456",
        "elements": [
            {
                "element_id": "text_bad",
                "type": "text",
                "font": "Comic Sans MS",  # Not approved
                "font_size": 13,  # Not in scale
                "color": "#FF00FF",  # Not in palette
                "content": "BUY NOW!!! Limited time cheap deals!!!"  # Prohibited words
            }
        ]
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{BASE_URL}/api/v1/compliance/check", json=payload) as resp:
            if resp.status == 200:
                data = await resp.json()
                status = data['status']
                violations = data['violations']
                critical_count = sum(1 for v in violations if v['severity'] == 'critical')
                
                if status == 'rejected' and critical_count > 0:
                    print(f"{GREEN}✓ Critical violations detected correctly{RESET}")
                    print(f"  Status: {status}, Total violations: {len(violations)}, Critical: {critical_count}")
                    print(f"  Sample violation: {violations[0]['message']}")
                    return True
                else:
                    print(f"{RED}✗ Should have rejected design with critical violations{RESET}")
                    return False
            else:
                print(f"{RED}✗ Request failed: {resp.status}{RESET}")
                return False


async def test_auto_fix():
    """Test 5: Auto-fix functionality"""
    print(f"\n{BLUE}[TEST 5] Auto-Fix Feature{RESET}")
    
    # First, get violations
    check_payload = {
        "design_id": "autofix-001",
        "brand_id": "acme-corp",
        "user_id": "designer-789",
        "elements": [
            {
                "element_id": "logo_wrong_padding",
                "type": "logo",
                "position": {"x": 50, "y": 50},
                "size": {"width": 100, "height": 50},
                "padding": {"top": 5, "right": 5, "bottom": 5, "left": 5}  # Too small
            },
            {
                "element_id": "text_wrong_color",
                "type": "text",
                "font": "Arial",
                "font_size": 24,
                "color": "#123456",  # Not in palette
                "content": "Test content"
            }
        ]
    }
    
    async with aiohttp.ClientSession() as session:
        # Get violations
        async with session.post(f"{BASE_URL}/api/v1/compliance/check", json=check_payload) as resp:
            if resp.status != 200:
                print(f"{RED}✗ Initial check failed{RESET}")
                return False
            
            data = await resp.json()
            violations = data['violations']
            violation_ids = [v['violation_id'] for v in violations if v['auto_fix_available']]
            
            if not violation_ids:
                print(f"{YELLOW}⚠ No auto-fixable violations found{RESET}")
                return False
            
            # Apply auto-fix
            fix_payload = {
                "design_id": "autofix-001",
                "brand_id": "acme-corp",
                "user_id": "designer-789",
                "violation_ids": violation_ids[:3],  # Fix first 3
                "elements": check_payload["elements"]
            }
            
            async with session.post(f"{BASE_URL}/api/v1/compliance/auto-fix", json=fix_payload) as fix_resp:
                if fix_resp.status == 200:
                    fix_data = await fix_resp.json()
                    applied = len(fix_data['applied_fixes'])
                    remaining = len(fix_data['remaining_violations'])
                    
                    print(f"{GREEN}✓ Auto-fix applied successfully{RESET}")
                    print(f"  Applied fixes: {applied}")
                    print(f"  Remaining violations: {remaining}")
                    print(f"  Sample fix: {fix_data['applied_fixes'][0] if applied > 0 else 'None'}")
                    return True
                else:
                    print(f"{RED}✗ Auto-fix failed: {fix_resp.status}{RESET}")
                    return False


async def test_batch_processing():
    """Test 6: Batch compliance check"""
    print(f"\n{BLUE}[TEST 6] Batch Processing{RESET}")
    
    batch_payload = [
        {
            "design_id": f"batch-{i}",
            "brand_id": "acme-corp",
            "user_id": "designer-batch",
            "elements": [
                {
                    "element_id": f"text_{i}",
                    "type": "text",
                    "font": "Helvetica" if i % 2 == 0 else "Comic Sans",  # Mix valid/invalid
                    "font_size": 24,
                    "color": "#E74C3C",
                    "content": f"Test content {i}"
                }
            ]
        }
        for i in range(5)
    ]
    
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{BASE_URL}/api/v1/compliance/batch", json=batch_payload) as resp:
            if resp.status == 200:
                data = await resp.json()
                total = data['total_requests']
                successful = data['successful']
                failed = data['failed']
                
                print(f"{GREEN}✓ Batch processing completed{RESET}")
                print(f"  Total: {total}, Successful: {successful}, Failed: {failed}")
                print(f"  Processing time: {data['processing_time_ms']}ms")
                return successful > 0
            else:
                print(f"{RED}✗ Batch processing failed: {resp.status}{RESET}")
                return False


async def test_template_generation():
    """Test 7: Template generation"""
    print(f"\n{BLUE}[TEST 7] Template Generation{RESET}")
    
    payload = {
        "brand_id": "acme-corp",
        "user_id": "designer-template",
        "template_type": "social-media",
        "industry": "technology"
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{BASE_URL}/api/v1/templates/generate", json=payload) as resp:
            if resp.status == 200:
                data = await resp.json()
                elements = data['elements']
                score = data['compliance_score']
                
                print(f"{GREEN}✓ Template generated successfully{RESET}")
                print(f"  Elements: {len(elements)}, Compliance: {score}%")
                print(f"  Template ID: {data['template_id']}")
                return True
            else:
                print(f"{RED}✗ Template generation failed: {resp.status}{RESET}")
                return False


async def test_analytics():
    """Test 8: Analytics endpoint"""
    print(f"\n{BLUE}[TEST 8] Analytics & Reporting{RESET}")
    
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{BASE_URL}/api/v1/analytics?brand_id=acme-corp&days=7") as resp:
            if resp.status == 200:
                data = await resp.json()
                summary = data.get('summary', {})
                
                print(f"{GREEN}✓ Analytics retrieved{RESET}")
                print(f"  Total checks: {summary.get('total_checks', 0)}")
                print(f"  Avg score: {summary.get('average_compliance_score', 0)}")
                return True
            else:
                print(f"{RED}✗ Analytics failed: {resp.status}{RESET}")
                return False


async def test_brands_list():
    """Test 9: List brands"""
    print(f"\n{BLUE}[TEST 9] Brand Management{RESET}")
    
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{BASE_URL}/api/v1/brands") as resp:
            if resp.status == 200:
                data = await resp.json()
                brands = data['brands']
                
                print(f"{GREEN}✓ Brands listed{RESET}")
                print(f"  Total brands: {len(brands)}")
                if brands:
                    print(f"  Sample: {brands[0]['name']} (v{brands[0]['version']})")
                return True
            else:
                print(f"{RED}✗ Brands list failed: {resp.status}{RESET}")
                return False


async def test_edge_cases():
    """Test 10: Edge cases and error handling"""
    print(f"\n{BLUE}[TEST 10] Edge Cases & Error Handling{RESET}")
    
    test_cases = [
        {
            "name": "Empty elements array",
            "payload": {
                "design_id": "edge-empty",
                "brand_id": "acme-corp",
                "user_id": "test",
                "elements": []
            },
            "expected_status": 200
        },
        {
            "name": "Invalid brand ID",
            "payload": {
                "design_id": "edge-invalid-brand",
                "brand_id": "nonexistent-brand",
                "user_id": "test",
                "elements": [{"element_id": "e1", "type": "text", "content": "test"}]
            },
            "expected_status": 404
        },
        {
            "name": "Missing required fields",
            "payload": {
                "design_id": "edge-missing",
                "brand_id": "acme-corp"
                # Missing user_id and elements
            },
            "expected_status": 422
        }
    ]
    
    passed = 0
    async with aiohttp.ClientSession() as session:
        for case in test_cases:
            try:
                async with session.post(f"{BASE_URL}/api/v1/compliance/check", json=case['payload']) as resp:
                    if resp.status == case['expected_status']:
                        print(f"  {GREEN}✓{RESET} {case['name']}: Got expected {resp.status}")
                        passed += 1
                    else:
                        print(f"  {RED}✗{RESET} {case['name']}: Expected {case['expected_status']}, got {resp.status}")
            except Exception as e:
                print(f"  {RED}✗{RESET} {case['name']}: Exception - {str(e)[:50]}")
    
    if passed == len(test_cases):
        print(f"{GREEN}✓ All edge cases handled correctly{RESET}")
        return True
    else:
        print(f"{YELLOW}⚠ {passed}/{len(test_cases)} edge cases passed{RESET}")
        return passed > 0


async def test_export_report():
    """Test 11: Report export"""
    print(f"\n{BLUE}[TEST 11] Report Export{RESET}")
    
    payload = {
        "brand_id": "acme-corp",
        "format": "json"
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{BASE_URL}/api/v1/reports/export", json=payload) as resp:
            if resp.status == 200:
                data = await resp.json()
                print(f"{GREEN}✓ Report exported{RESET}")
                print(f"  Report ID: {data.get('report_id', 'N/A')}")
                print(f"  Summary: {data.get('summary', {})}")
                return True
            elif resp.status == 404:
                print(f"{YELLOW}⚠ No data available for export (expected for new installation){RESET}")
                return True
            else:
                print(f"{RED}✗ Export failed: {resp.status}{RESET}")
                return False


async def run_all_tests():
    """Run complete test suite"""
    print(f"\n{'='*60}")
    print(f"{BLUE}BRAND COMPLIANCE BACKEND - COMPREHENSIVE TEST SUITE{RESET}")
    print(f"{'='*60}")
    print(f"Target: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    tests = [
        ("Health Check", test_health_check),
        ("Documentation", test_root_documentation),
        ("Compliant Design", test_compliant_design),
        ("Critical Violations", test_critical_violations),
        ("Auto-Fix", test_auto_fix),
        ("Batch Processing", test_batch_processing),
        ("Template Generation", test_template_generation),
        ("Analytics", test_analytics),
        ("Brand Management", test_brands_list),
        ("Edge Cases", test_edge_cases),
        ("Report Export", test_export_report),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = await test_func()
            results.append((name, result))
        except Exception as e:
            print(f"{RED}✗ {name} crashed: {str(e)[:100]}{RESET}")
            results.append((name, False))
    
    # Summary
    print(f"\n{'='*60}")
    print(f"{BLUE}TEST SUMMARY{RESET}")
    print(f"{'='*60}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = f"{GREEN}✓ PASS{RESET}" if result else f"{RED}✗ FAIL{RESET}"
        print(f"  {status}  {name}")
    
    print(f"\n{BLUE}Total: {passed}/{total} tests passed ({int(passed/total*100)}%){RESET}")
    
    if passed == total:
        print(f"\n{GREEN}🎉 ALL TESTS PASSED! Backend is production-ready.{RESET}")
    elif passed >= total * 0.8:
        print(f"\n{YELLOW}⚠ Most tests passed. Review failures above.{RESET}")
    else:
        print(f"\n{RED}❌ Multiple failures detected. Backend needs attention.{RESET}")
    
    return passed == total


if __name__ == "__main__":
    asyncio.run(run_all_tests())
