
from unittest.mock import Mock
import pipeline


def test_research_pipeline_success(monkeypatch):

    # Mock search agent
    search_agent = Mock()
    search_agent.invoke.return_value = {
        "messages": [
            Mock(content="Search results about AI")
        ]
    }

    # Mock reader agent
    reader_agent = Mock()
    reader_agent.invoke.return_value = {
        "messages": [
            Mock(content="Detailed scraped content about AI")
        ]
    }

    # Mock writer and critic chains
    writer_chain = Mock()
    writer_chain.invoke.return_value = "AI Research Report"

    critic_chain = Mock()
    critic_chain.invoke.return_value = "Report score: 8/10"

    # Replace actual agents and chains with mocks
    monkeypatch.setattr(
        pipeline, "build_search_agent", lambda: search_agent
    )

    monkeypatch.setattr(
        pipeline, "build_reader_agents", lambda: reader_agent
    )

    monkeypatch.setattr(
        pipeline, "writer_chain", writer_chain
    )

    monkeypatch.setattr(
        pipeline, "critic_chain", critic_chain
    )

    # Execute actual pipeline function
    result = pipeline.run_research_pipeline("Artificial Intelligence")

    # Check returned results
    assert result["search_results"] == "Search results about AI"

    assert result["scraped_content"] == "Detailed scraped content about AI"

    assert result["report"] == "AI Research Report"

    assert result["feedback"] == "Report score: 8/10"

    # Check that all four components were called
    search_agent.invoke.assert_called_once()
    reader_agent.invoke.assert_called_once()
    writer_chain.invoke.assert_called_once()
    critic_chain.invoke.assert_called_once()
