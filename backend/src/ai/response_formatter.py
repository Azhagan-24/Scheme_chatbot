# backend/src/ai/response_formatter.py

def format_scheme_response(schemes: list) -> str:
    """
    Formats a list of scheme documents into a detailed, conversational assistant-style reply.
    Includes: name, eligibility, benefits, documents, and apply link.
    """

    if not schemes:
        return "😕 I couldn’t find any relevant schemes at the moment. Could you provide more details so I can refine the search?"

    response = "🎯 Based on your profile, here are some government schemes that might be perfect for you:\n\n"

    for idx, scheme in enumerate(schemes[:10], start=1):
        name = scheme.get("name", "Unnamed Scheme")
        eligibility = scheme.get("eligibility", {})
        benefits = scheme.get("benefits", "N/A")
        documents = scheme.get("documents_required", [])
        apply_link = scheme.get("apply_link", "Not Available")

        eligibility_lines = []
        if isinstance(eligibility, dict):
            for key, val in eligibility.items():
                eligibility_lines.append(f"- **{key.capitalize()}**: {val}")
        elif isinstance(eligibility, str):
            eligibility_lines.append(f"- {eligibility}")
        else:
            eligibility_lines.append("- Information not available")

        doc_list = "\n    • " + "\n    • ".join(documents) if documents else "    • Not specified"

        response += f"""
🔹 **{idx}. {name}**

**✅ Eligibility:**
{chr(10).join(eligibility_lines)}

**🎁 Benefits:**
{benefits}

**📝 Required Documents:**
{doc_list}

**🔗 How to Apply:**
{apply_link}

"""

    response += "\n💡 Would you like help applying for any of these? Or shall I find more options?"
    return response
