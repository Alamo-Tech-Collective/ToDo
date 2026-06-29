# Django + HTMX To-Do App Workshop

## Project Overview

This is a hands-on workshop project for **Alamo Tech Collective** (in collaboration with **Alamo Python**) that teaches developers how to build a Django application with HTMX.

**The core concept:** Build one to-do app with Django + HTMX, where every action
(add, toggle, delete, paginate) is an instant partial-page update instead of a
full-page reload. Attendees see how little it takes — a CDN script tag, a handful
of `hx-*` attributes, and views that return HTML fragments — to get a snappy,
SPA-like feel without writing any JavaScript or standing up a separate frontend.

## Workshop Details

- **Event Type:** Workshop (90-120 minutes)
- **Target Audience:** Intermediate Python/Django developers (15-20 attendees)
- **Facilitators:** Alamo Tech Collective + Alamo Python (joint facilitation)
- **Location:** 10200 San Pedro Ave, San Antonio, TX 78216
- **Expected Attendance:** 15-20 people

## Project Goals

### Educational Objectives
- Show how HTMX turns full-page reloads into instant partial-page updates
- Teach the server-side pattern: views that return HTML fragments, not just whole pages
- Teach when to use HTMX vs. full JavaScript frameworks
- Provide production-ready code patterns attendees can reuse

### Technical Requirements
- Docker-based for easy setup (eliminate environment issues)
- Simple to-do app with CRUD operations
- One clear Django + HTMX implementation (no parallel versions to maintain)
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
teaching moment rather than a toy. The row-level swaps carry the active `?page=`
along so toggle/delete stay on the right page.

### Django + HTMX Implementation
- The browser loads one full HTML page on the first request; after that, HTMX
  swaps in fragments. Partial page updates, no full reloads:
  - Add task → list region re-renders (new task lands on page 1, pagination stays honest)
  - Check/uncheck task → just that `<li>` row swaps
  - Delete task → the row is removed from the DOM
  - Paginate → `hx-get` swaps the list region and `hx-push-url` keeps `?page=` in the address bar
- Uses HTMX attributes: `hx-post`, `hx-get`, `hx-target`, `hx-swap`, `hx-push-url`
- Most views return a *partial* template; only the first GET returns the full page
- CSRF works via a single `hx-headers` on `<body>` (sends `X-CSRFToken` on every
  HTMX request), so individual controls don't each need a `{% csrf_token %}` field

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
    │       ├── base.html      # Base template (loads HTMX, sets CSRF header)
    │       ├── task_list.html # Full page: add form + included list partial
    │       └── partials/      # HTMX fragments the views return
    │           ├── task_row.html   # one <li> (toggle response)
    │           └── task_list.html  # the list region (add/paginate response)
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

## Git Strategy

Single line of development on `main` — one Django + HTMX app, no parallel
versions to keep in sync. Attendees clone `main` and have the finished app to run,
read, and extend.

## Workshop Flow

### Phase 1: Run it & read it (40-50 min)
1. **Setup (15 min):** Everyone runs `docker compose up` and loads the app
2. **Use it (5 min):** Add, toggle, delete, paginate — note there are no full-page reloads
3. **Code walkthrough (20 min):** Models, views, forms, then the templates —
   trace one action (e.g. toggle) from the `hx-post` in `task_row.html` to the
   view that returns the row partial

### Phase 2: Build a feature (30-45 min)
1. **HTMX fundamentals (10 min):** `hx-post`/`hx-get`, `hx-target`, `hx-swap`,
   and how a Django view returns a fragment instead of a page
2. **Add a feature together (15 min):** e.g. inline edit, or a "clear completed" button
3. **Challenge round (10 min):** Attendees extend it on their own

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
- **Fragments over pages:** Views return the smallest partial that changed (a row,
  the list region) — only the first GET returns a full page
- **Reuse templates:** The full page `{% include %}`s the same partials the views
  re-render, so markup lives in one place
- **CSRF once:** Set `hx-headers` with `X-CSRFToken` on `<body>` so every HTMX
  request is covered without per-control `{% csrf_token %}` fields
- **No custom JS:** HTMX is the only script; reach for `hx-*` attributes, not handlers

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
- The repo (`main`)
- Link to HTMX documentation
- Django + HTMX integration guides
- Curated list of real-world HTMX examples

### Optional Blog Post
Title: "Building a Django To-Do App with HTMX (and No JavaScript)"
- Event recap with photos
- Walk through the toggle/delete/paginate swaps
- Key takeaways from attendees
- Link to GitHub repo

## Testing Checklist

Before pushing to GitHub, verify:
- [ ] Docker build succeeds
- [ ] `docker compose up` starts server
- [ ] Migrations run automatically
- [ ] http://localhost:8000 loads
- [ ] HTMX loaded from CDN
- [ ] Can create tasks (list re-renders, no full reload)
- [ ] Can complete/uncomplete tasks (just the row swaps)
- [ ] Can delete tasks (row removed, no full reload)
- [ ] Pagination works via HTMX and keeps `?page=` in the URL
- [ ] CSRF works (the `hx-headers` token on `<body>`)
- [ ] `python manage.py test` passes
- [ ] README instructions work for someone unfamiliar with project
- [ ] No secrets/credentials in repo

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
3. **Attendees understand** how HTMX swaps fragments and how Django returns them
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
