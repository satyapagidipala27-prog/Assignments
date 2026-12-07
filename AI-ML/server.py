
import json
import logging

from mcp.server.fastmcp import FastMCP

# Configure logging
logging.basicConfig(
    filename="mcp_server.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# Create MCP server
mcp = FastMCP("Training Management Server")

# Sample read-only course data
COURSES = {
    1: {
        "course_id": 1,
        "name": "Python Programming",
        "duration": "4 weeks",
        "level": "Beginner"
    },
    2: {
        "course_id": 2,
        "name": "Java Programming",
        "duration": "6 weeks",
        "level": "Intermediate"
    },
    3: {
        "course_id": 3,
        "name": "Machine Learning",
        "duration": "8 weeks",
        "level": "Advanced"
    }
}


# RESOURCE 1: Training information
@mcp.resource("training://info")
def get_training_info() -> str:
    """Provides general training program information."""
    return (
        "Training Management System\n"
        "Available courses: Python, Java, Machine Learning\n"
        "This server provides read-only training information."
    )


# RESOURCE 2: Course catalog
@mcp.resource("training://courses")
def get_course_catalog() -> str:
    """Provides the complete course catalog."""
    return json.dumps(list(COURSES.values()), indent=2)


# TOOL 1: List all courses
@mcp.tool()
def list_courses() -> dict:
    """Returns all available courses."""
    logger.info("Tool called: list_courses")

    return {
        "success": True,
        "count": len(COURSES),
        "courses": list(COURSES.values())
    }


# TOOL 2: Get course by ID
@mcp.tool()
def get_course(course_id: int) -> dict:
    """Returns details of a course using its ID."""

    logger.info("Tool called: get_course")

    if course_id <= 0:
        logger.warning("Invalid course ID received")
        raise ValueError("Course ID must be a positive integer.")

    course = COURSES.get(course_id)

    if course is None:
        logger.warning("Requested course is unavailable")

        return {
            "success": False,
            "error": "Course not found."
        }

    return {
        "success": True,
        "course": course
    }


# TOOL 3: Get training summary
@mcp.tool()
def get_training_summary() -> dict:
    """Returns a summary of available training courses."""

    logger.info("Tool called: get_training_summary")

    return {
        "success": True,
        "total_courses": len(COURSES),
        "course_names": [
            course["name"] for course in COURSES.values()
        ],
        "read_only": True
    }


# Start MCP server
if __name__ == "__main__":
    logger.info("Starting Training Management MCP Server")
    mcp.run(transport="stdio")
