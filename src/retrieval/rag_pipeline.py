import json
import logging
import re
import urllib.error
import urllib.request
import os

from src.retrieval.retriever import FinancialRetriever


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL",
    "http://localhost:11434"
).rstrip("/")

OLLAMA_URL = f"{OLLAMA_BASE_URL}/api/generate"

LLM_MODEL = "llama3.1:8b"

DEFAULT_TOP_K = 5

MIN_RELEVANCE_SCORE = 0.40

MAX_CONTEXT_LENGTH = 12000

REQUEST_TIMEOUT = 180


# --------------------------------------------------
# LOGGING
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# RAG PIPELINE
# --------------------------------------------------

class FinancialRAGPipeline:

    def __init__(self):

        logger.info("Initializing Financial RAG Pipeline...")

        self.retriever = FinancialRetriever()

        logger.info("Financial RAG Pipeline initialized.")

    # --------------------------------------------------
    # CHECK FOR QUANTITATIVE QUESTIONS
    # --------------------------------------------------

    @staticmethod
    def is_quantitative_question(query):

        patterns = [
            r"\bhow much\b",
            r"\bwhat was the (total )?(revenue|profit|loss|eps|ebitda)\b",
            r"\bwhat is the (exact )?(revenue|profit|loss|eps|ebitda)\b",
            r"\bcalculate\b",
            r"\bcompute\b",
            r"\bexact figure\b",
            r"\bfinancial value\b",
            r"\bpercentage value\b",
            r"\bfinancial ratio\b",
            r"\bwhat percentage\b",
            r"\bhow many crores\b"
        ]

        return any(
            re.search(pattern, query, re.IGNORECASE)
            for pattern in patterns
        )

    # --------------------------------------------------
    # BUILD CONTEXT
    # --------------------------------------------------



    @staticmethod
    def build_context(results):

        context_parts = []
        sources = []
        current_length = 0

        for result in results:

            text = result.get("text", "")

            if not isinstance(text, str) or not text.strip():
                continue

            source_id = len(sources) + 1

            source = {
                "source_id": source_id,
                "ticker": result.get("ticker"),
                "financial_year": result.get("financial_year"),
                "source_file": result.get("source_file"),
                "page_number": result.get("page_number"),
                "chunk_id": result.get("chunk_id"),
                "relevance_score": round(
                    float(result.get("score", 0) or 0), 4
                )
            }

            header = (
                f"[SOURCE {source_id}]\n"
                f"Company: {source['ticker']}\n"
                f"Financial Year: {source['financial_year']}\n"
                f"Document: {source['source_file']}\n"
                f"PDF Page: {source['page_number']}\n\n"
                "Content:\n"
            )

            separator = "\n\n" if context_parts else ""

            available_length = (
                MAX_CONTEXT_LENGTH
                - current_length
                - len(separator)
                - len(header)
            )

            if available_length <= 0:
                break


            clean_text = text.strip()

            # If previous sources already exist, do not add
            # another source unless its complete text fits.
            if len(clean_text) > available_length and context_parts:
                break

            # Allow truncation only when this is the first source.
            included_text = clean_text[:available_length]

            context_part = header + included_text

            context_parts.append(context_part)
            sources.append(source)

            current_length += len(separator) + len(context_part)

            # Stop after including a truncated first source.
            if len(included_text) < len(clean_text):
                break

        context = "\n\n".join(context_parts)

        return context, sources

    @staticmethod
    def validate_citations(answer, sources):

        if not answer or not answer.strip():

            return {
                "valid": False,
                "reason": "Generated answer is empty.",
                "used_sources": []
            }

        citation_pattern = r"\[SOURCE\s+(\d+)\]"

        citations = re.findall(
            citation_pattern,
            answer,
            re.IGNORECASE
        )

        if not citations:

            return {
                "valid": False,
                "reason": "Answer does not contain source citations.",
                "used_sources": []
            }

        available_ids = {
            str(source["source_id"])
            for source in sources
        }

        invalid_ids = [
            citation
            for citation in citations
            if citation not in available_ids
        ]

        if invalid_ids:

            return {
                "valid": False,
                "reason": (
                    "Answer contains references to unavailable "
                    f"sources: {sorted(set(invalid_ids))}"
                ),
                "used_sources": sorted(set(citations))
            }

        return {
            "valid": True,
            "reason": None,
            "used_sources": sorted(set(citations))
        }

        # --------------------------------------------------
    # VALIDATE CITATION COVERAGE
    # --------------------------------------------------


    @staticmethod
    def validate_citation_coverage(answer):

        if not isinstance(answer, str) or not answer.strip():
            return {
                "valid": False,
                "reason": "Empty answer",
                "uncited_sentences": []
            }

        # Attach citations placed immediately after punctuation
        # to the sentence they are intended to support.


        normalized_answer = re.sub(
            r"([.!?])\s+((?:\[SOURCE\s+\d+\]\s*)+)",
            lambda match: (
                " " + match.group(2).strip() +
                match.group(1) + " "
            ),
            answer.strip()
        )

        sentences = re.split(
            r"(?<=[.!?])\s+",
            normalized_answer
        )

        uncited_sentences = []

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            if not re.search(
                r"\[SOURCE\s+\d+\]",
                sentence
            ):
                uncited_sentences.append(sentence)

        return {
            "valid": len(uncited_sentences) == 0,
            "reason": (
                "All sentences contain citations"
                if not uncited_sentences
                else "One or more sentences are missing citations"
            ),
            "uncited_sentences": uncited_sentences
        }

    # --------------------------------------------------
    # BUILD LLM PROMPT
    # --------------------------------------------------




    @staticmethod
    def build_prompt(query, context):

        prompt = f"""
You are a professional corporate financial research assistant.

Your task is to analyze annual report excerpts and explain
company strategy, business priorities, risks and opportunities.

STRICT RULES:

1. Use ONLY the supplied annual report context.

2. Focus on qualitative research:
   - Business strategy and priorities
   - Technology and innovation
   - Business transformation
   - Risk management
   - Market opportunities
   - Operational developments
   - Management commentary
   - Future outlook

3. Do NOT independently report, calculate, estimate,
   or reproduce financial figures, ratios, EPS, revenue,
   profit, growth percentages or other numerical claims.

4. Verified financial figures must come from the
   PostgreSQL Financial Analytics Engine.

5. If financial figures are requested, explain that
   verified database analytics should be used.

6. Never invent facts or company initiatives.

7. Every factual statement must include citations
   such as [SOURCE 1].

8. Distinguish documented facts from interpretations.

9. If evidence is insufficient, explicitly say so.

10. Keep the response structured, concise and professional.

ANNUAL REPORT CONTEXT:

{context}

USER QUESTION:

{query}

ANSWER:
"""
        return prompt

    # --------------------------------------------------
    # GENERATE RESPONSE USING OLLAMA
    # --------------------------------------------------

    @staticmethod
    def generate_answer(prompt):

        payload = {
            "model": LLM_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 700
            }
        }

        request = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json"
            },
            method="POST"
        )

        try:

            with urllib.request.urlopen(
                request,
                timeout=REQUEST_TIMEOUT
            ) as response:

                response_data = json.loads(
                    response.read().decode("utf-8")
                )

                eval_count = response_data.get("eval_count", 0)
                eval_duration = response_data.get("eval_duration", 0)

                prompt_eval_count = response_data.get("prompt_eval_count", 0)
                prompt_eval_duration = response_data.get("prompt_eval_duration", 0)

                total_duration = response_data.get("total_duration", 0)

                tokens_per_second = (
                    eval_count / (eval_duration / 1_000_000_000)
                    if eval_duration > 0 else 0
                )

                logger.info(
                    "OLLAMA PERFORMANCE | "
                    f"Generated tokens: {eval_count} | "
                    f"Generation speed: {tokens_per_second:.2f} tokens/sec | "
                    f"Prompt tokens: {prompt_eval_count} | "
                    f"Prompt evaluation: {prompt_eval_duration / 1e9:.2f}s | "
                    f"Total generation time: {total_duration / 1e9:.2f}s"
                )

            answer = response_data.get(
                "response", ""
            ).strip()

            if not answer:

                raise RuntimeError(
                    "Ollama returned an empty response."
                )

            return answer

        except urllib.error.URLError as error:

            raise RuntimeError(
                f"Unable to connect to Ollama: {error}"
            ) from error

        except TimeoutError as error:

            raise RuntimeError(
                "Ollama request timed out."
            ) from error

    # --------------------------------------------------
    # MAIN QUESTION ANSWERING FUNCTION
    # --------------------------------------------------

    def ask(
        self,
        query,
        ticker=None,
        financial_year=None,
        top_k=DEFAULT_TOP_K
    ):

        if not query or not query.strip():

            raise ValueError(
                "Question cannot be empty."
            )

        query = query.strip()

        logger.info(
            f"Processing question: {query}"
        )

        # ----------------------------------------------
        # STEP 1: Route quantitative questions
        # ----------------------------------------------

        if self.is_quantitative_question(query):

            return {
                "status": "routed",
                "question": query,
                "answer": (
                    "This question requires verified financial "
                    "figures or calculations. Please use the "
                    "Financial Analytics Engine, which retrieves "
                    "data from the validated PostgreSQL database. "
                    "The RAG pipeline is designed for narrative "
                    "research rather than authoritative financial "
                    "calculations."
                ),
                "sources": [],
                "retrieved_chunks": 0
            }

        # ----------------------------------------------
        # STEP 2: Retrieve relevant documents
        # ----------------------------------------------

        results = self.retriever.search(
            query=query,
            top_k=top_k,
            ticker=ticker,
            financial_year=financial_year
        )

        if not results:

            return {
                "status": "insufficient_evidence",
                "question": query,
                "answer": (
                    "I could not find relevant information "
                    "in the indexed annual reports."
                ),
                "sources": [],
                "retrieved_chunks": 0
            }

        # ----------------------------------------------
        # STEP 3: Relevance filtering
        # ----------------------------------------------

        relevant_results = [
            result
            for result in results
            if result.get("score", 0)
            >= MIN_RELEVANCE_SCORE
        ]

        if not relevant_results:

            return {
                "status": "insufficient_evidence",
                "question": query,
                "answer": (
                    "The retrieved annual report passages "
                    "do not provide sufficiently relevant "
                    "evidence to answer this question."
                ),
                "sources": [],
                "retrieved_chunks": 0
            }

        # ----------------------------------------------
        # STEP 4: Build context
        # ----------------------------------------------

        context, sources = self.build_context(
            relevant_results
        )

        if not context.strip():

            return {
                "status": "insufficient_evidence",
                "question": query,
                "answer": (
                    "No usable document context was found."
                ),
                "sources": [],
                "retrieved_chunks": 0
            }

        # ----------------------------------------------
        # STEP 5: Build prompt
        # ----------------------------------------------

        prompt = self.build_prompt(
            query=query,
            context=context
        )

        # ----------------------------------------------
        # STEP 6: Generate answer
        # ----------------------------------------------



        answer = self.generate_answer(prompt)

        citation_check = self.validate_citations(
            answer=answer,
            sources=sources
        )

        if not citation_check["valid"]:

            logger.warning(
                "RAG citation validation failed: %s",
                citation_check["reason"]
            )

            return {
                "status": "insufficient_evidence",
                "question": query,
                "answer": (
                    "The generated response could not be "
                    "verified against the retrieved annual "
                    "report sources. Please try rephrasing "
                    "the question."
                ),
                "sources": sources,
                "retrieved_chunks": len(relevant_results),
                "citation_validation": citation_check
            }

        logger.info(
            "RAG answer generated successfully."
        )

        # ----------------------------------------------
        # STEP 7: Return structured response
        # ----------------------------------------------

        return {
            "status": "success",
            "question": query,
            "answer": answer,
            "sources": sources,
            "retrieved_chunks": len(relevant_results),
            "citation_validation": citation_check
        }

    # --------------------------------------------------
    # CLOSE CONNECTIONS
    # --------------------------------------------------

    def close(self):

        if self.retriever:

            self.retriever.close()

            logger.info(
                "Financial RAG Pipeline closed."
            )


# --------------------------------------------------
# MANUAL TEST
# --------------------------------------------------

def main():

    rag = FinancialRAGPipeline()

    try:

        result = rag.ask(
            query=(
                "What are TCS's artificial intelligence "
                "and technology initiatives?"
            ),
            ticker="TCS",
            financial_year="FY2024-25",
            top_k=5
        )

        print("\n" + "=" * 80)
        print("FINANCIAL RAG PIPELINE")
        print("=" * 80)

        print("\nStatus:")
        print(result["status"])

        print("\nQuestion:")
        print(result["question"])

        print("\nAnswer:")
        print(result["answer"])

        print("\nSources:")

        for source in result["sources"]:

            print(
                f"\n[{source['source_id']}] "
                f"{source['ticker']} | "
                f"{source['financial_year']}"
            )

            print(
                f"Document: {source['source_file']}"
            )

            print(
                f"PDF Page: {source['page_number']}"
            )

            print(
                f"Relevance: {source['relevance_score']}"
            )

        print(
            f"\nRetrieved Chunks: "
            f"{result['retrieved_chunks']}"
        )

        print("\n" + "=" * 80)

    finally:

        rag.close()


if __name__ == "__main__":
    main()
