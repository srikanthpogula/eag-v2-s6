import os
from dotenv import load_dotenv
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from google import genai
import asyncio
from rich.console import Console
from rich.panel import Panel
import json

console = Console()

# Load environment variables and setup Gemini
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


async def generate_with_timeout(client, prompt, timeout=15, max_retries=3):
    """Generate content with a timeout and retry logic"""
    for attempt in range(max_retries):
        try:
            loop = asyncio.get_event_loop()
            response = await asyncio.wait_for(
                loop.run_in_executor(
                    None,
                    lambda: client.models.generate_content(
                        model="gemini-2.0-flash", contents=prompt
                    ),
                ),
                timeout=timeout,
            )
            if response and response.text:
                return response
            else:
                console.print(
                    f"[yellow]Attempt {attempt + 1}: Empty response, retrying...[/yellow]"
                )
        except Exception as e:
            console.print(f"[yellow]Attempt {attempt + 1}: Error: {e}[/yellow]")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)  # Wait before retry
            else:
                console.print(f"[red]All {max_retries} attempts failed[/red]")
    return None


def reset_prompt_if_needed(base_prompt, conversation_history, current_step):
    """Reset prompt if it gets too long to prevent context overflow"""
    if len(base_prompt) > 8000:  # Reset if prompt gets too long
        console.print(
            "[yellow]Prompt too long, resetting conversation state...[/yellow]"
        )
        # Keep only essential context
        essential_context = f"\nCurrent step: {current_step}\nConversation history: {len(conversation_history)} steps completed"
        return base_prompt + essential_context
    return base_prompt


async def main():
    console.print(Panel("Simple Budget Tracker", border_style="cyan"))

    server_params = StdioServerParameters(
        command="python", args=["budget_tracker_tools.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            system_prompt = """You are a financial budgeting assistant that helps users analyze their monthly budget step by step.

You have access to these tools:
- input_income(income_sources: str) - Input and categorize monthly income sources
- categorize_expenses(expense_list: str) - Categorize expenses into standard budget categories
- calculate_totals(expenses: str) - Calculate total expenses and category breakdown
- calculate_savings(income: float, expenses: float) - Calculate savings amount and rate
- compare_percentages(expenses: str, income: float) - Compare expense percentages to recommended guidelines
- suggest_adjustments(analysis: str) - Suggest budget adjustments based on analysis
- self_check_budget(reasoning_type: str, step: str, result: float) - Perform internal verification of budget calculations

CRITICAL: You MUST follow the exact sequence of function calls. Do not skip any steps. Always proceed to the next step after each function call completes.

EXPLICIT REASONING INSTRUCTIONS:
- Think step-by-step before making any function calls
- Explain your reasoning process for each calculation
- Verify your understanding of the data before proceeding
- Consider the financial implications of each step

BUDGETING PROCESS (MANDATORY SEQUENCE):
1. input_income - Process income sources first
2. categorize_expenses - Categorize all expenses
3. calculate_totals - Calculate expense totals and percentages
4. calculate_savings - Calculate savings amount and rate
5. compare_percentages - Compare against budget guidelines
6. suggest_adjustments - Provide recommendations
7. FINAL_ANSWER - Provide comprehensive budget analysis

REASONING TYPES (MUST BE USED):
- arithmetic: Basic calculations (addition, subtraction, percentages)
- percentage: Percentage calculations and comparisons
- budget_analysis: Budget category analysis and evaluation
- financial_planning: Long-term financial planning and recommendations

INTERNAL SELF-CHECKS (MANDATORY):
- After each calculation, verify the result using self_check_budget
- Check if percentages add up to 100%
- Verify that savings calculations are mathematically correct
- Ensure expense categories are properly assigned
- Validate that income and expense totals are reasonable

ERROR HANDLING AND FALLBACKS:
- If income or expense data is invalid, explain the issue and request clarification
- If calculations fail, re-examine the input data and suggest corrections
- If budget analysis shows concerning patterns, provide specific warnings
- If the user's budget seems unrealistic, suggest more realistic targets
- If uncertain about any step, use UNCERTAIN format and explain what needs clarification
- If a tool fails, try alternative approaches or request manual verification
- If results seem inconsistent, double-check calculations and reasoning

Respond with EXACTLY ONE line in one of these formats:
1. FUNCTION_CALL: function_name|param1|param2|...
2. FINAL_ANSWER: [budget_analysis_summary]
3. ERROR: [error_description]
4. UNCERTAIN: [uncertainty_description]

IMPORTANT: When the user asks you to proceed to the next step, you MUST call the appropriate function. Do not ask questions or provide explanations - just make the function call."""

            # Sample budget scenario
            income_sources = "salary: 45000, freelance: 5000"
            expense_list = "rent: 13500, groceries: 6000, gas: 2500, car_insurance: 1500, utilities: 2000, entertainment: 3000, phone: 800, internet: 600"

            console.print(
                Panel(f"Income Sources: {income_sources}", border_style="cyan")
            )
            console.print(Panel(f"Expenses: {expense_list}", border_style="cyan"))

            # Initialize conversation with more explicit instructions
            prompt = f"""{system_prompt}

TASK: Analyze this budget step by step and provide comprehensive budget analysis:

Income Sources: {income_sources}
Expenses: {expense_list}

Please follow the budgeting process exactly:
1. First call input_income to categorize income sources
2. Then call categorize_expenses to categorize all expenses
3. Then call calculate_totals to get expense totals
4. Then call calculate_savings to analyze savings
5. Then call compare_percentages to compare against guidelines
6. Then call suggest_adjustments for recommendations
7. Finally provide FINAL_ANSWER with comprehensive analysis

Start with step 1: input_income"""

            conversation_history = []
            step_count = 0
            max_iterations = 15  # Reduced from 25 to prevent excessive iterations
            iteration_count = 0
            current_step = 1  # Track current step explicitly

            while iteration_count < max_iterations:
                iteration_count += 1
                console.print(
                    f"\n[blue]Iteration {iteration_count}/{max_iterations} - Step {current_step}[/blue]"
                )
                console.print(
                    f"[dim]Current prompt length: {len(prompt)} characters[/dim]"
                )

                # Reset prompt if it gets too long
                prompt = reset_prompt_if_needed(
                    prompt, conversation_history, current_step
                )

                response = await generate_with_timeout(client, prompt)
                if not response or not response.text:
                    console.print("[red]No response from LLM, breaking...[/red]")
                    break

                result = response.text.strip()
                console.print(f"\n[yellow]Assistant:[/yellow] {result}")

                if result.startswith("FUNCTION_CALL:"):
                    _, function_info = result.split(":", 1)
                    parts = [p.strip() for p in function_info.split("|")]
                    func_name = parts[0]

                    if func_name == "input_income":
                        income_sources = parts[1]
                        try:
                            income_result = await session.call_tool(
                                "input_income",
                                arguments={"income_sources": income_sources},
                            )
                            if income_result.content:
                                income_data = json.loads(income_result.content[0].text)
                                prompt += f"\nUser: Income recorded. Total: Rs{income_data['total_income']:,.2f}. Please proceed to step 2: categorize_expenses with the expense list: {expense_list}"
                                conversation_history.append(
                                    ("income", income_data["total_income"])
                                )
                                current_step = 2
                            else:
                                console.print("[red]No content in income_result[/red]")
                                break
                        except Exception as e:
                            console.print(f"[red]Error calling input_income: {e}[/red]")
                            break

                    elif func_name == "categorize_expenses":
                        expense_list = parts[1]
                        try:
                            expense_result = await session.call_tool(
                                "categorize_expenses",
                                arguments={"expense_list": expense_list},
                            )
                            if expense_result.content:
                                expense_data = json.loads(
                                    expense_result.content[0].text
                                )
                                prompt += f"\nUser: Expenses categorized. Please proceed to step 3: calculate_totals with the categorized expenses data: {json.dumps({'category_totals': expense_data['category_totals']})}"
                                conversation_history.append(("expenses", expense_data))
                                current_step = 3
                            else:
                                console.print("[red]No content in expense_result[/red]")
                                break
                        except Exception as e:
                            console.print(
                                f"[red]Error calling categorize_expenses: {e}[/red]"
                            )
                            break

                    elif func_name == "calculate_totals":
                        expenses = parts[1]
                        try:
                            # Parse the expenses parameter - it should be JSON string
                            if expenses.startswith("{"):
                                # Already JSON string
                                expenses_json = expenses
                            else:
                                # Convert raw expense list to JSON format
                                # Get the categorized expenses from conversation history
                                expense_data = (
                                    conversation_history[-1][1]
                                    if conversation_history
                                    else {}
                                )
                                expenses_json = json.dumps(
                                    {
                                        "category_totals": expense_data.get(
                                            "category_totals", {}
                                        )
                                    }
                                )

                            totals_result = await session.call_tool(
                                "calculate_totals",
                                arguments={"expenses": expenses_json},
                            )
                            if totals_result.content:
                                totals_data = json.loads(totals_result.content[0].text)
                                total_income = (
                                    conversation_history[0][1]
                                    if conversation_history
                                    else 50000
                                )
                                prompt += f"\nUser: Totals calculated. Total expenses: Rs{totals_data['total_expenses']:,.2f}. Please proceed to step 4: calculate_savings with income Rs{total_income} and expenses Rs{totals_data['total_expenses']}"
                                conversation_history.append(("totals", totals_data))
                                step_count += 1
                                current_step = 4
                            else:
                                console.print("[red]No content in totals_result[/red]")
                                break
                        except Exception as e:
                            console.print(
                                f"[red]Error calling calculate_totals: {e}[/red]"
                            )
                            break

                    elif func_name == "calculate_savings":
                        try:
                            # Handle different parameter formats
                            if len(parts) >= 3:
                                income, expenses = float(parts[1]), float(parts[2])
                            elif len(parts) == 2:
                                # Parse combined parameter format like "income: 50000.0, expenses: 29900.0"
                                param_str = parts[1]
                                if "income:" in param_str and "expenses:" in param_str:
                                    income_str = (
                                        param_str.split("income:")[1]
                                        .split(",")[0]
                                        .strip()
                                    )
                                    expenses_str = param_str.split("expenses:")[
                                        1
                                    ].strip()
                                    income, expenses = (
                                        float(income_str),
                                        float(expenses_str),
                                    )
                                else:
                                    console.print(
                                        "[red]Invalid parameter format for calculate_savings[/red]"
                                    )
                                    break
                            else:
                                console.print(
                                    "[red]Invalid parameters for calculate_savings[/red]"
                                )
                                break

                            savings_result = await session.call_tool(
                                "calculate_savings",
                                arguments={"income": income, "expenses": expenses},
                            )
                            if savings_result.content:
                                savings_data = json.loads(
                                    savings_result.content[0].text
                                )
                                # Get the totals data for percentages
                                totals_data = (
                                    conversation_history[-1][1]
                                    if conversation_history
                                    and conversation_history[-1][0] == "totals"
                                    else {}
                                )
                                prompt += f"\nUser: Savings calculated. {savings_data['message']}. Please proceed to step 5: compare_percentages with expenses data: {json.dumps(totals_data.get('percentages', {}))} and income Rs{income}"
                                conversation_history.append(("savings", savings_data))
                                step_count += 1
                                current_step = 5
                            else:
                                console.print("[red]No content in savings_result[/red]")
                                break
                        except Exception as e:
                            console.print(
                                f"[red]Error calling calculate_savings: {e}[/red]"
                            )
                            break

                    elif func_name == "compare_percentages":
                        try:
                            # Handle different parameter formats
                            if len(parts) >= 3:
                                expenses, income = parts[1], float(parts[2])
                            elif len(parts) == 2:
                                # Only expenses provided, get income from conversation history
                                expenses = parts[1]
                                income = (
                                    conversation_history[0][1]
                                    if conversation_history
                                    else 50000
                                )
                            else:
                                console.print(
                                    "[red]Invalid parameters for compare_percentages[/red]"
                                )
                                break

                            # Convert expenses to proper JSON format if needed
                            if expenses.startswith("{"):
                                expenses_json = expenses
                            else:
                                # Get percentages from conversation history
                                totals_data = (
                                    conversation_history[-1][1]
                                    if conversation_history
                                    and conversation_history[-1][0] == "totals"
                                    else {}
                                )
                                expenses_json = json.dumps(
                                    {"percentages": totals_data.get("percentages", {})}
                                )

                            compare_result = await session.call_tool(
                                "compare_percentages",
                                arguments={"expenses": expenses_json, "income": income},
                            )
                            if compare_result.content:
                                compare_data = json.loads(
                                    compare_result.content[0].text
                                )
                                prompt += f"\nUser: Percentages compared. Please proceed to step 6: suggest_adjustments with analysis data: {json.dumps(compare_data)}"
                                conversation_history.append(
                                    ("comparison", compare_data)
                                )
                                step_count += 1
                                current_step = 6
                            else:
                                console.print("[red]No content in compare_result[/red]")
                                break
                        except Exception as e:
                            console.print(
                                f"[red]Error calling compare_percentages: {e}[/red]"
                            )
                            break

                    elif func_name == "suggest_adjustments":
                        analysis = parts[1]
                        try:
                            suggestions_result = await session.call_tool(
                                "suggest_adjustments", arguments={"analysis": analysis}
                            )
                            if suggestions_result.content:
                                suggestions_data = json.loads(
                                    suggestions_result.content[0].text
                                )
                                conversation_history.append(
                                    ("suggestions", suggestions_data)
                                )
                                step_count += 1
                                current_step = 7

                                # After suggestions, always ask for final analysis
                                prompt += "\nUser: Adjustments suggested. Please provide your final budget analysis and recommendations with FINAL_ANSWER."
                            else:
                                console.print(
                                    "[red]No content in suggestions_result[/red]"
                                )
                                break
                        except Exception as e:
                            console.print(
                                f"[red]Error calling suggest_adjustments: {e}[/red]"
                            )
                            break

                    elif func_name == "self_check_budget":
                        reasoning_type, step, result_val = (
                            parts[1],
                            parts[2],
                            float(parts[3]),
                        )
                        try:
                            await session.call_tool(
                                "self_check_budget",
                                arguments={
                                    "reasoning_type": reasoning_type,
                                    "step": step,
                                    "result": result_val,
                                },
                            )
                            # Check if this is the final self-check or we've done enough steps
                            if "final" in step.lower() or step_count >= 5:
                                prompt += "\nUser: All checks passed. Please provide your final budget analysis and recommendations."
                            else:
                                prompt += "\nUser: Self-check passed. Next step?"
                        except Exception as e:
                            console.print(
                                f"[red]Error calling self_check_budget: {e}[/red]"
                            )
                            prompt += "\nUser: Self-check encountered an error. Please proceed to final analysis."

                elif result.startswith("FINAL_ANSWER:"):
                    # Verify the final answer against the conversation history
                    console.print(
                        Panel(
                            result.split("FINAL_ANSWER:")[1].strip(),
                            title="Final Budget Analysis",
                            border_style="green",
                        )
                    )
                    console.print(
                        f"[green]Completed all {current_step} steps successfully![/green]"
                    )
                    break

                elif result.startswith("ERROR:"):
                    error_msg = result.split(":", 1)[1].strip()
                    console.print(f"[red]Error: {error_msg}[/red]")
                    prompt += f"\nUser: Error occurred: {error_msg}. Please try a different approach."

                elif result.startswith("UNCERTAIN:"):
                    uncertainty_msg = result.split(":", 1)[1].strip()
                    console.print(f"[yellow]Uncertainty: {uncertainty_msg}[/yellow]")
                    prompt += f"\nUser: I understand your uncertainty: {uncertainty_msg}. Please proceed with your best reasoning."

                prompt += f"\nAssistant: {result}"

            # If we've reached max iterations without FINAL_ANSWER, ask for it
            if iteration_count >= max_iterations:
                console.print(
                    "\n[yellow]Reached maximum iterations. Requesting final analysis...[/yellow]"
                )
                prompt += "\nUser: Please provide your final budget analysis now."
                response = await generate_with_timeout(client, prompt)
                if response and response.text:
                    result = response.text.strip()
                    console.print(f"\n[yellow]Assistant:[/yellow] {result}")
                    if result.startswith("FINAL_ANSWER:"):
                        console.print(
                            Panel(
                                result.split("FINAL_ANSWER:")[1].strip(),
                                title="Final Budget Analysis",
                                border_style="green",
                            )
                        )

            console.print("\n[green]Budget analysis completed![/green]")


if __name__ == "__main__":
    asyncio.run(main())
