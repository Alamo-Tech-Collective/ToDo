# Django + HTMX To-Do App Workshop

## Project Overview

This is a hands-on workshop project for **Alamo Tech Collective** (in collaboration with **Alamo Python**) that teaches developers how to progressively enhance Django applications with HTMX.

**The core concept:** Build the same to-do app twice
1. **Django-only version** (traditional full-page reloads)
2. **HTMX-enhanced version** (instant partial-page updates)

This demonstrates the UX difference between traditional Django and HTMX-enhanced Django using identical backend code.

## Workshop Details

- **Event Type:** Workshop (90-120 minutes)
- **Target Audience:** Intermediate Python/Django developers (15-20 attendees)
- **Facilitators:** Alamo Tech Collective + Alamo Python (joint facilitation)
- **Location:** 10200 San Pedro Ave, San Antonio, TX 78216
- **Expected Attendance:** 15-20 people

## Project Goals

### Educational Objectives
- Show the difference between full-page and partial-page updates
- Demonstrate progressive enhancement (same templates, minimal changes)
- Teach when to use HTMX vs. full JavaScript frameworks
- Provide production-ready code patterns attendees can reuse

### Technical Requirements
- Docker-based for easy setup (eliminate environment issues)
- Simple to-do app with CRUD operations
- Clear separation between Django-only and HTMX-enhanced versions
- Ready to push to GitHub for distribution

## Technology Stack

- **Backend:** Django 5.2 (LTS — supported into 2028)
- **Frontend:** Django templates, HTMX 2.x, minimal CSS (keep focus on functionality)
- **Database:** SQLite (simple, no external dependencies)
- **Deployment:** Docker + Docker Compose
- **Version Control:** Git (GitHub repository)

## Application Features

### Core To-Do App Functionality
1. **Create tasks** - Add new tasks to the list
2. **List tasks** - Display all tasks, newest first, **paginated at 5 tasks per page** (uses Django's `Paginator`)
3. **Complete/uncomplete tasks** - Toggle task completion status
4. **Delete tasks** - Remove tasks from the list
5. **Edit tasks** (optional/stretch) - Inline editing of task text

Pagination is intentional: it gives the workshop a reason to add 6+ tasks and makes
the HTMX partial-update story (which has to keep the current page coherent) a real
teaching moment rather than a toy. The toggle and delete views preserve the active
`?page=` across the redirect/partial response.

### Django-Only Implementation (v1.0 - main branch)
- Traditional Django forms with POST requests
- Full page reload on every action:
  - Add task → page reloads
  - Check/uncheck task → page reloads
  - Delete task → page reloads
- Uses Django's built-in CSRF protection
- Demonstrates standard Django patterns

### HTMX-Enhanced Implementation (v2.0 - htmx-enhanced branch)
- Same backend views, minimal modifications
- Partial page updates:
  - Add task → new task appends to list instantly
  - Check/uncheck task → just that row updates
  - Delete task → row removes from DOM without reload
- Uses HTMX attributes: `hx-post`, `hx-get`, `hx-target`, `hx-swap`
- CSRF tokens still work (Django integration)

## File Structure

```
django-htmx-todo/
├── README.md                   # Setup instructions for workshop attendees
├── CLAUDE.md                   # This file - project context
├── docker-compose.yml          # Docker orchestration
├── Dockerfile                  # Django app container
├── requirements.txt            # Python dependencies
├── .gitignore                  # Git exclusions
├── .dockerignore              # Docker build exclusions
├── manage.py                   # Django management script
├── todo_project/               # Django project directory
│   ├── __init__.py
│   ├── settings.py            # Django settings
│   ├── urls.py                # Root URL configuration
│   ├── wsgi.py
│   └── asgi.py
└── tasks/                      # Django app for to-do functionality
    ├── __init__.py
    ├── models.py              # Task model
    ├── views.py               # Views (list, create, update, delete)
    ├── urls.py                # App URL patterns
    ├── forms.py               # Django forms
    ├── admin.py               # Django admin configuration
    ├── templates/
    │   └── tasks/
    │       ├── base.html      # Base template
    │       ├── task_list.html # Main to-do list view
    │       └── partials/      # HTMX partial templates (v2.0)
    │           ├── task_row.html
    │           └── task_list.html
    └── static/
        └── tasks/
            ├── css/
            │   └── style.css  # Minimal styling
            └── js/
                └── (empty - no custom JS needed)
```

## Data Model

### Task Model
```python
class Task(models.Model):
    title = models.CharField(max_length=200)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title
```

Simple, focused model. No user authentication needed (keeps workshop focused).

## Docker Configuration

### Dockerfile Requirements
- Python 3.11+ base image
- Install dependencies from requirements.txt
- Copy project files
- Expose port 8000
- Run Django development server with hot reload

### docker-compose.yml Requirements
- Single service: `web` (Django app)
- Volume mount for live code changes during workshop
- Port mapping: 8000:8000
- Auto-restart on failure
- Run migrations on startup

### requirements.txt (Minimal)
```
Django>=5.2,<5.3
```

HTMX is loaded via CDN in templates (no Python dependency).

## Git Branch Strategy

### main branch (Django-only)
- Traditional Django implementation
- Full-page reloads on all actions
- Distributed to workshop attendees as starting point
- Tagged as `v1.0-django-only`

### htmx-enhanced branch
- HTMX integration
- Partial page updates
- Shows what changes from main → htmx-enhanced
- Tagged as `v2.0-htmx-enhanced`

Attendees can `git diff main htmx-enhanced` to see exactly what changed.

## Workshop Flow

### Phase 1: Django-Only (45-60 min)
1. **Setup (15 min):** Everyone runs `docker compose up`
2. **Code walkthrough (15 min):** Models, views, templates, forms
3. **Experience the clunkiness (5 min):** Use the app, notice full-page reloads
4. **Identify pain points (10 min):** Pairs discuss what feels clunky

### Phase 2: HTMX Enhancement (30-45 min)
1. **Add HTMX CDN (5 min):** One script tag in base template
2. **First HTMX feature (15 min):** Convert task completion to partial update
3. **Challenge round (10 min):** Attendees add task deletion
4. **Compare versions (5 min):** Side-by-side before/after demo

### Phase 3: Q&A and Wrap-up (15 min)
- When to use HTMX vs React/Vue
- Scaling considerations
- Resources and next steps

## Brand Voice (Alamo Tech Collective)

The code comments, README, and any workshop materials should follow ATC's brand voice:
- **Developer-to-developer** tone (conversational, not corporate)
- **Technically confident** without being gatekeeping
- **Practical over theoretical** (real code, not pseudocode)
- **Inclusive to all skill levels** (intermediate baseline, but explain concepts)
- **Slightly irreverent** (dry wit okay, no corporate buzzwords)

### Words to Use
hackerspace, collective, build, ship, deploy, real-world, practical, hands-on, level up, community

### Words to Avoid
synergy, leverage, stakeholders, circle back, thought leader, disrupt, paradigm, ecosystem (unless literal)

## Development Guidelines

### Code Quality Standards
- **PEP 8 compliant** Python code
- **Clear, descriptive variable names** (no abbreviations unless obvious)
- **Comments explain "why"**, not "what" (code should be self-documenting)
- **Django best practices:** CBVs where appropriate, FBVs for simple cases
- **Security:** CSRF protection, no hardcoded secrets
- **Simplicity:** Resist over-engineering. This is a teaching tool.

### Template Guidelines
- Use Django template language (DTL), not Jinja2
- Semantic HTML5
- Minimal CSS (functionality over aesthetics)
- Accessible (proper labels, ARIA where needed)
- Mobile-friendly (responsive, but simple)

### HTMX Integration Principles
- **Progressive enhancement:** Django-only version works without HTMX
- **Minimal changes:** Don't rewrite views, just return partial HTML
- **Same templates where possible:** Use template inheritance/includes
- **CSRF tokens:** Ensure Django CSRF works with HTMX requests

## Pre-Workshop Distribution

### README.md Should Include
1. **One-paragraph project description**
2. **Prerequisites:** Docker Desktop installed
3. **Setup instructions:** 3 steps (clone, cd, docker compose up)
4. **Verify it works:** Check http://localhost:8000
5. **Troubleshooting:** Common Docker issues
6. **Workshop day:** What to expect

### Pre-Workshop Email (1 week before)
- Link to GitHub repo
- Setup instructions
- Troubleshooting Slack channel
- Encourage testing before workshop day

## Post-Workshop Follow-Up

### Resources to Share
- Both versions (main + htmx-enhanced branches)
- Link to HTMX documentation
- Django + HTMX integration guides
- Curated list of real-world HTMX examples

### Optional Blog Post
Title: "From Full-Page Reloads to Instant Updates: Our HTMX Journey"
- Event recap with photos
- Before/after code comparison
- Key takeaways from attendees
- Link to GitHub repo

## Testing Checklist

Before pushing to GitHub, verify:
- [ ] Docker build succeeds
- [ ] `docker compose up` starts server
- [ ] Migrations run automatically
- [ ] http://localhost:8000 loads
- [ ] Can create tasks
- [ ] Can complete/uncomplete tasks
- [ ] Can delete tasks
- [ ] Page reloads on every action (Django-only version)
- [ ] README instructions work for someone unfamiliar with project
- [ ] No secrets/credentials in repo

For HTMX branch, additionally verify:
- [ ] HTMX loaded from CDN
- [ ] Task completion updates without full reload
- [ ] Task deletion removes row without reload
- [ ] Task creation appends without reload
- [ ] CSRF tokens still work

## Context for Claude Code

When working on this project, prioritize:
1. **Simplicity** - This is a teaching tool, not a production app
2. **Clarity** - Code should be readable by intermediate Django developers
3. **Workshop-ready** - Easy setup, minimal dependencies, clear progression
4. **Docker-first** - Everything should work in the container
5. **ATC brand voice** - Follow the tone guidelines above

If making architectural decisions, lean toward:
- Function-based views over class-based (easier to understand)
- Explicit over implicit (clear > clever)
- Fewer files over more abstraction
- Inline templates for partials (workshop attendees can see everything)

## Repository Information

- **Organization:** Alamo Tech Collective (github.com/orgs/Alamo-Tech-Collective)
- **Repo name:** `django-htmx-todo` (to be created)
- **License:** MIT (open source, educational)
- **Primary maintainer:** Zelifcam/ATC workshop team

## Success Criteria

This project succeeds if:
1. **All attendees** can run `docker compose up` and see the app
2. **Workshop flows smoothly** (no environment troubleshooting)
3. **Attendees understand** the difference between Django-only and HTMX
4. **Code is reusable** - attendees can adapt it for their projects
5. **Feedback is positive** - "I learned something practical I can use"

## Additional Notes

- Keep database simple (SQLite, no migrations complexity)
- No user authentication (keeps focus on HTMX patterns)
- No fancy CSS frameworks (Bootstrap/Tailwind add cognitive load)
- No JavaScript (except HTMX library from CDN)
- Assume attendees know basic Django (models, views, templates)
- Don't assume attendees know Docker (hence the clear README)

---

**This project is part of Alamo Tech Collective's mission to build San Antonio's tech community through practical, hands-on learning experiences.**

For questions or contributions, reach out via:
- Website: alamotechcollective.com
- Meetup: meetup.com/alamotechcollective
- GitHub: github.com/orgs/Alamo-Tech-Collective
