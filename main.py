"""
Multi-Agent Translation Workflow Demo

Demonstrates the difference between single-agent and multi-agent approaches
for translation with independent review and iterative refinement.
"""

import logging
import json
from providers.gemini import GeminiProvider
from comparison.single_vs_multi import compare_approaches

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(message)s'
)

# Suppress verbose Gemini logs
logging.getLogger('google.generativeai').setLevel(logging.WARNING)


def print_section(title: str) -> None:
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def print_metrics_comparison(comparison: dict) -> None:
    """Print formatted metrics comparison."""
    print_section("COMPARISON SUMMARY")
    
    single = comparison["single_agent"]
    multi = comparison["multi_agent"]
    
    print("📊 METRICS COMPARISON")
    print("-" * 80)
    
    print(f"\n{'Metric':<30} {'Single-Agent':<25} {'Multi-Agent':<25}")
    print("-" * 80)
    
    # Execution time
    single_time = single["metrics"]["execution_time_seconds"]
    multi_time = multi["metrics"]["execution_time_seconds"]
    print(f"{'Execution Time':<30} {single_time:<25.3f}s {multi_time:<25.3f}s")
    
    # LLM calls
    single_calls = single["metrics"]["llm_call_count"]
    multi_calls = multi["metrics"]["llm_call_count"]
    print(f"{'LLM Calls':<30} {single_calls:<25} {multi_calls:<25}")
    
    # Revisions
    multi_revisions = multi.get("revisions", 0)
    print(f"{'Revisions':<30} {'-':<25} {multi_revisions:<25}")
    
    # Token usage
    single_tokens = single["metrics"]["token_usage"]["total_tokens"]
    multi_tokens = multi["metrics"]["token_usage"]["total_tokens"]
    print(f"{'Total Tokens':<30} {single_tokens:<25} {multi_tokens:<25}")
    
    # Scores
    single_score = single["score"]
    multi_score = multi["score"]
    print(f"{'Final Score':<30} {single_score:<25}/10 {multi_score:<25}/10")
    
    # Status
    multi_status = multi.get("status", "N/A")
    print(f"{'Final Status':<30} {'N/A':<25} {multi_status:<25}")
    
    print("-" * 80)
    
    # Analysis
    print("\n📈 ANALYSIS")
    print("-" * 80)
    
    if multi_calls > single_calls:
        call_increase = ((multi_calls - single_calls) / single_calls * 100)
        print(f"• Multi-agent used {call_increase:.0f}% more LLM calls")
    
    if multi_time > single_time:
        time_increase = ((multi_time - single_time) / single_time * 100)
        print(f"• Multi-agent took {time_increase:.0f}% more time")
    
    if multi_tokens > single_tokens:
        token_increase = ((multi_tokens - single_tokens) / single_tokens * 100)
        print(f"• Multi-agent used {token_increase:.0f}% more tokens")
    
    if multi_score and single_score:
        if multi_score > single_score:
            print(f"• Multi-agent achieved higher quality score (+{multi_score - single_score} points)")
        elif multi_score == single_score:
            print(f"• Both approaches achieved the same quality score")
        else:
            print(f"• Single-agent achieved higher quality score (+{single_score - multi_score} points)")
    
    if multi_revisions > 0:
        print(f"• Multi-agent performed {multi_revisions} revision(s) based on feedback")
    
    print("\n💡 KEY INSIGHTS")
    print("-" * 80)
    print("• Single-agent: Faster, cheaper, simpler - good for straightforward tasks")
    print("• Multi-agent: Independent validation, iterative refinement - better for")
    print("  high-value workflows where quality and correctness are critical")
    print("-" * 80)


def main():
    """Run the demo comparing single-agent vs multi-agent translation."""
    
    print_section("MULTI-AGENT TRANSLATION WORKFLOW DEMO")
    
    # Example text
    original_text = (
        "Artificial intelligence is revolutionizing the way software developers "
        "build applications, enabling them to create more intelligent and "
        "responsive systems."
    )
    
    print(f"Original Text ({' English'}):")
    print(f"  {original_text}")
    print(f"\nTarget Language: Hindi")
    print(f"\nThis demo will:")
    print("  1. Translate using a single-agent approach (one LLM call)")
    print("  2. Translate using multi-agent approach (specialized Translator + Reviewer)")
    print("  3. Compare the results, metrics, and trade-offs")
    
    try:
        # Initialize provider
        print("\n🔧 Initializing Gemini provider...")
        provider = GeminiProvider()
        print("✓ Provider initialized successfully")
        
        # Run comparison
        print("\n🚀 Starting translation comparison...\n")
        comparison = compare_approaches(
            original_text,
            source_language="English",
            target_language="Hindi",
            provider=provider
        )
        
        # Display translations
        print_section("TRANSLATION RESULTS")
        
        print("📝 SINGLE-AGENT TRANSLATION:")
        print("-" * 80)
        print(comparison["single_agent"]["translation"])
        print(f"\nSelf-review score: {comparison['single_agent']['score']}/10")
        
        print("\n📝 MULTI-AGENT TRANSLATION:")
        print("-" * 80)
        print(comparison["multi_agent"]["translation"])
        print(f"\nReviewer score: {comparison['multi_agent']['score']}/10")
        print(f"Status: {comparison['multi_agent']['status']}")
        print(f"Revisions: {comparison['multi_agent']['revisions']}")
        
        # Display metrics comparison
        print_metrics_comparison(comparison)
        
        # Save results
        print_section("SAVING RESULTS")
        with open("comparison_results.json", "w", encoding="utf-8") as f:
            json.dump(comparison, f, indent=2, ensure_ascii=False)
        print("✓ Results saved to: comparison_results.json")
        
        print_section("DEMO COMPLETED SUCCESSFULLY")
        
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("\nPlease ensure:")
        print("  1. You have created a .env file")
        print("  2. GEMINI_API_KEY is set in the .env file")
        print("  3. Run: cp .env.example .env")
        print("  4. Edit .env and add your Gemini API key")
        return 1
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
