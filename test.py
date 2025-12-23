from syntax.tools.agent import create_agent, AgentConfig

# Enable debug mode untuk melihat response DeepSeek
config = AgentConfig(
    verbose=True,    # Tampilkan progress
    debug=True,      # Tampilkan full response DeepSeek
    max_iterations=5
)

agent = create_agent("IUC6dYWimldIolaDbB3hvtlUnWnmhPN8U6UuwfOIdkvYFFmKOk2oMUJ9wAlla221", config)

# Test dengan task sederhana
result = agent.run_agentic_loop("cek system lingkungan anda")

# Check hasilnya
if result["success"]:
    print(f"✅ Success: {result['final_output']}")
else:
    print(f"❌ Error: {result['error']}")
    
    # Debug: lihat iterations
    for it in result["iterations"]:
        print(f"\nIteration {it.iteration}:")
        print(f"  Action: {it.action}")
        print(f"  Response: {it.response_text[:200]}")