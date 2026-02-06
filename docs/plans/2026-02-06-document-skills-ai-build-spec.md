# Document Skills MCP - AI-Build Spec
**Date:** 2026-02-06
**Project:** Document Skills Model Context Protocol System
**Status:** Phase 1-2 Complete | Phase 3 Planning
**Format:** AI-Build Spec Template (for Implementation & Integration)

---

## Quick Summary

**What We Have:**
- ✅ Complete Python backend with 3 core systems (Phase 0, 1, 2)
- ✅ Slide decomposition engine with VL model integration
- ✅ Templating system with 5 slide strategies
- ✅ 1,104-slide library indexed and queryable
- ✅ Variable detection and replacement pipeline
- ✅ FastAPI server exposing backend capabilities
- ✅ 448 comprehensive tests (100% passing)

**What We Need:**
- ❌ Frontend UI integration (currently 15% shell)
- ❌ Real-time slide generation interface
- ❌ Knowledge Graph search UI
- ❌ AI content generation buttons
- ❌ Drag-and-drop canvas for slide assembly
- ❌ Production deployment infrastructure

**The Gap:**
Backend is production-ready with 844-node Knowledge Graph, Ollama AI (llama3.2:3b), and full pipeline orchestration. Frontend exists as basic TLDraw + React shell but features aren't wired to backend API endpoints.

---

## Problem & Goals

### The Problem

We built a powerful backend system capable of:
1. Decomposing PowerPoint slides into reusable components
2. Indexing 1,104 slides from Foundever's library
3. Detecting and replacing {{variables}} intelligently
4. Generating slides using AI and templates
5. Recommending slides via Knowledge Graph semantic search

**But:** Users can't access these capabilities because the frontend only exists as a minimal shell. The TLDraw canvas renders, but none of the backend features are wired up for user interaction.

### The Goal

Build a production-ready web interface that:
- Connects users to the complete backend capabilities
- Provides intuitive slide generation and search
- Enables drag-and-drop canvas workflows
- Supports real-time AI content assistance
- Delivers a smooth, responsive UX

**Success = Users can generate Foundever-branded slides in < 2 minutes using the web UI.**

---

## Scope

### In Scope (MVP - Phase 3)

**Core Features to Build:**

1. **Slide Library Browser** (Priority 1)
   - Search 1,104-slide library by keyword
   - Filter by domain category (10 categories)
   - Filter by RFP section (9 sections)
   - Filter by Foundever solution
   - Preview slide thumbnails
   - "Add to Canvas" button

2. **AI Content Generator** (Priority 1)
   - Text input for slide topic
   - Dropdown: slide type (title, bullets, comparison, data)
   - "Generate with AI" button → calls `/api/generate-slide`
   - Display generated slide on canvas
   - Edit generated content inline

3. **Knowledge Graph Search** (Priority 2)
   - Search bar: "Find slides about..."
   - Display semantic search results (844 nodes)
   - Show relationship scores
   - "Add to Deck" for top results

4. **Canvas Workspace** (Priority 1)
   - TLDraw infinite canvas (already exists)
   - Drag slides from library onto canvas
   - Arrange slides visually
   - Export to PowerPoint button → calls `/api/export-deck`

5. **Variable Replacement UI** (Priority 3)
   - Detect {{placeholders}} in selected slides
   - Show replacement form
   - Fill values → update slides
   - Preview before export

**Technical Integration:**

- Wire React components to FastAPI backend (`http://localhost:8000`)
- Implement API client with TypeScript types
- Add state management (React Context or Zustand)
- Build UI components (shadcn/ui + Tailwind)
- Handle loading/error states
- Add authentication (basic auth for MVP)

### Out of Scope (Post-MVP)

- **Sketch-to-Slide (TLDraw Phase 3):** User draws layout → system generates slide
  *(Defer to Phase 4 - requires make-real integration)*

- **Multiplayer Collaboration:** Real-time co-editing
  *(Defer - requires tldraw-sync-cloudflare)*

- **Advanced Branding:** Custom themes, logos, fonts
  *(Backend exists in `design/` modules, frontend deferred)*

- **Media Library:** Image/icon upload and management
  *(Backend exists in `media/` modules, frontend deferred)*

- **Animations:** Slide transitions and effects
  *(Backend exists in `interactivity/` modules, frontend deferred)*

- **Agentic AI Migration:** CrewAI orchestration layer
  *(Separate initiative - see 2026-02-05-agentic-migration-plan.md)*

### Design Decisions

**Why TLDraw + PPTXGenJS?**
- TLDraw: Infinite canvas ideal for visual slide assembly
- PPTXGenJS: Client-side PowerPoint generation (no server file handling)
- Matches existing frontend skeleton

**Why React + Vite?**
- Already set up in `slide-editor/`
- Fast dev server with HMR
- TypeScript support

**API Architecture:**
- Backend: FastAPI (Python) at port 8000
- Frontend: Vite dev server at port 5173
- Communication: REST API with JSON payloads
- File format: Base64-encoded PPTX for downloads

---

## Experience & UX

### User Journey: Generate a Client Deck

**Scenario:** Sales rep needs to create a 5-slide deck for a financial services client.

**Current State (No Frontend):**
1. User can't access system
2. Must manually create slides in PowerPoint
3. Takes 2+ hours

**Future State (With Frontend):**
1. User opens `http://localhost:5173/`
2. Searches library: "financial services onboarding"
3. Sees 8 relevant slides with thumbnails
4. Drags 5 slides onto canvas
5. Clicks slide → "Replace Variables" → fills `{{client_name}}`, `{{industry}}`
6. Clicks "Export Deck" → downloads `client_deck.pptx`
7. Opens in PowerPoint → ready to present
8. **Total time: < 2 minutes**

### Key UX Principles

1. **Speed First:** Every action < 500ms response time
2. **Visual Feedback:** Loading spinners, success toasts
3. **Forgiving:** Undo/redo for canvas operations
4. **Minimal Clicks:** Search → Preview → Add → Export (4 clicks max)
5. **Self-Explanatory:** No training needed for basic use

### Wireframe (ASCII)

```
┌──────────────────────────────────────────────────────────────┐
│  Foundever Slide Generator                    [Export Deck]  │
├──────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌──────────────────────────────────┐  │
│  │ Library Search  │  │   Canvas (TLDraw)                │  │
│  ├─────────────────┤  │                                  │  │
│  │ [Search...]     │  │   ┌─────┐  ┌─────┐              │  │
│  │                 │  │   │Slide│  │Slide│              │  │
│  │ Results:        │  │   │  1  │  │  2  │              │  │
│  │ ┌────────┐      │  │   └─────┘  └─────┘              │  │
│  │ │ Slide  │ [+]  │  │                                  │  │
│  │ │ Title  │      │  │   ┌─────┐                       │  │
│  │ └────────┘      │  │   │Slide│                       │  │
│  │ ┌────────┐      │  │   │  3  │                       │  │
│  │ │ Slide  │ [+]  │  │   └─────┘                       │  │
│  │ │ Bullets│      │  │                                  │  │
│  │ └────────┘      │  │                                  │  │
│  │                 │  │                                  │  │
│  │ [Generate AI]   │  │                                  │  │
│  └─────────────────┘  └──────────────────────────────────┘  │
│  Knowledge Graph: 844 nodes | Ollama: llama3.2:3b           │
└──────────────────────────────────────────────────────────────┘
```

### Component Structure

```typescript
src/
├── components/
│   ├── SlideLibraryBrowser.tsx   // Search & filter slides
│   ├── SlideCard.tsx              // Thumbnail + metadata
│   ├── CanvasWorkspace.tsx        // TLDraw wrapper
│   ├── AIContentGenerator.tsx     // Generate slide form
│   ├── KnowledgeGraphSearch.tsx   // Semantic search
│   ├── VariableReplacer.tsx       // Replace {{vars}}
│   └── ExportButton.tsx           // Download PPTX
├── hooks/
│   ├── useSlides.ts               // Fetch slides API
│   ├── useKnowledgeGraph.ts       // Search KG
│   ├── useAIGenerate.ts           // Generate content
│   └── useExport.ts               // Export deck
├── lib/
│   ├── api-client.ts              // FastAPI client
│   └── types.ts                   // TypeScript types
└── pages/
    └── Home.tsx                   // Main app layout
```

---

## Delivery Plan

### Phase 3A: Core Integration (Week 1)

**Goal:** Wire backend to frontend basics

**Tasks:**
1. ✅ Create TypeScript API client for FastAPI endpoints
   - GET `/api/health` → system status
   - POST `/api/generate-slide` → create slide
   - POST `/api/export-deck` → download PPTX
   - GET `/api/library/search` → search slides

2. ✅ Build `useSlides` hook
   - Fetch slide library on mount
   - Cache results in React state
   - Handle loading/error states

3. ✅ Create `SlideCard` component
   - Display slide thumbnail (PNG preview)
   - Show metadata (title, category, voice score)
   - "Add to Canvas" button

4. ✅ Wire `CanvasWorkspace`
   - Import existing TLDraw canvas
   - Add slides as canvas elements
   - Handle drag-and-drop from library

**Deliverable:** Users can search library and add slides to canvas

---

### Phase 3B: AI Content Generation (Week 2)

**Goal:** Enable AI-powered slide creation

**Tasks:**
1. ✅ Build `AIContentGenerator` form
   - Input: slide topic (text)
   - Select: slide type (dropdown)
   - Select: theme (Foundever, Professional, Minimal)
   - Button: "Generate with AI"

2. ✅ Create `useAIGenerate` hook
   - POST to `/api/generate-slide`
   - Parse Base64 PPTX response
   - Convert to canvas element
   - Add to TLDraw canvas

3. ✅ Add loading states
   - Show spinner while generating
   - Toast notification on success
   - Error handling with retry button

**Deliverable:** Users can generate slides via AI input

---

### Phase 3C: Knowledge Graph Search (Week 3)

**Goal:** Semantic search across 844 nodes

**Tasks:**
1. ✅ Build `KnowledgeGraphSearch` component
   - Search input: "Find slides about..."
   - API: GET `/api/kg/search?query={text}`
   - Display results with relationship scores
   - "Add to Deck" button for each result

2. ✅ Create `useKnowledgeGraph` hook
   - Debounced search (300ms delay)
   - Cache recent searches
   - Highlight matching keywords

3. ✅ Visualize relationships (optional)
   - Show connected slides
   - Display edge weights
   - "Explore Related" button

**Deliverable:** Users can semantically search slides

---

### Phase 3D: Export & Variables (Week 4)

**Goal:** Complete end-to-end workflow

**Tasks:**
1. ✅ Build `ExportButton`
   - Collect all slides from canvas
   - POST to `/api/export-deck`
   - Download Base64 PPTX as file
   - Filename: `foundever_deck_{timestamp}.pptx`

2. ✅ Create `VariableReplacer`
   - Scan selected slides for `{{placeholders}}`
   - Show form with detected variables
   - User fills values
   - Update slide content via API
   - Refresh canvas preview

3. ✅ Add authentication
   - Basic auth modal on app load
   - Store token in localStorage
   - Add Authorization header to API calls

**Deliverable:** Full workflow from search → generate → export

---

### Phase 3E: Polish & Deploy (Week 5)

**Goal:** Production-ready UI

**Tasks:**
1. ✅ UI polish
   - Consistent spacing (Tailwind)
   - Color scheme (Foundever brand)
   - Responsive design (mobile-friendly)
   - Keyboard shortcuts (Cmd+E = export)

2. ✅ Performance optimization
   - Lazy load slide thumbnails
   - Virtualized list for 1,104 slides
   - Debounced search inputs
   - Memoized components

3. ✅ Error handling
   - Network error messages
   - Fallback UI for failed loads
   - Retry mechanisms
   - User-friendly error text

4. ✅ Documentation
   - User guide (docs/USER_GUIDE.md)
   - Developer guide (docs/DEVELOPER_GUIDE.md)
   - API reference (docs/API_REFERENCE.md)

5. ✅ Deployment
   - Docker container for backend
   - Nginx reverse proxy
   - SSL certificate (Let's Encrypt)
   - Domain: slides.foundever.com (example)

**Deliverable:** Production-ready system

---

## Technical Architecture

### System Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         User Browser                         │
│        (React + TLDraw + PPTXGenJS @ localhost:5173)        │
└────────────────────┬────────────────────────────────────────┘
                     │ HTTP/JSON
                     ↓
┌─────────────────────────────────────────────────────────────┐
│              FastAPI Backend (Port 8000)                     │
├─────────────────────────────────────────────────────────────┤
│  Endpoints:                                                  │
│  • POST /api/generate-slide  → AI slide generation          │
│  • POST /api/export-deck     → Multi-slide PPTX export      │
│  • GET  /api/library/search  → Search slide library          │
│  • GET  /api/kg/search       → Knowledge Graph query        │
│  • POST /api/variables       → Replace {{placeholders}}     │
└────────────────────┬────────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
        ↓            ↓            ↓
┌───────────┐  ┌──────────┐  ┌────────────┐
│   Ollama  │  │Knowledge │  │   Slide    │
│  LLM API  │  │  Graph   │  │  Library   │
│ (llama3.2)│  │(844nodes)│  │ (1,104pcs) │
└───────────┘  └──────────┘  └────────────┘
```

### API Endpoints

#### 1. Generate Slide
```http
POST /api/generate-slide
Content-Type: application/json

{
  "variant": "bullets_simple",
  "content": {
    "title": "Customer Service Excellence",
    "bullets": [
      "Respond promptly",
      "Professional tone",
      "Follow up"
    ]
  },
  "theme": "foundever"
}

Response:
{
  "slide_id": "slide_20260206_143022",
  "pptx_base64": "UEsDBBQABgAIAAAA...",
  "png_preview": "data:image/png;base64,iVBOR...",
  "metadata": {
    "created_at": "2026-02-06T14:30:22Z",
    "variant": "bullets_simple"
  }
}
```

#### 2. Export Deck
```http
POST /api/export-deck
Content-Type: application/json

{
  "slides": [
    {"slide_id": "slide_123"},
    {"slide_id": "slide_456"}
  ],
  "output_format": "pptx"
}

Response:
{
  "download_url": "/downloads/foundever_deck_20260206.pptx",
  "file_size_mb": 2.3,
  "slide_count": 2
}
```

#### 3. Search Library
```http
GET /api/library/search?query=onboarding&category=EverSuite&min_score=7

Response:
{
  "results": [
    {
      "slide_id": "lib_0042",
      "title": "Digital Onboarding Process",
      "category": "EverSuite",
      "voice_score": 8.5,
      "thumbnail_url": "/thumbs/lib_0042.png"
    },
    ...
  ],
  "total": 23
}
```

#### 4. Knowledge Graph Search
```http
GET /api/kg/search?query=customer+retention&top_k=10

Response:
{
  "results": [
    {
      "slide_id": "lib_0156",
      "title": "Retention Strategies",
      "similarity_score": 0.92,
      "connections": ["lib_0157", "lib_0201"]
    },
    ...
  ]
}
```

### Frontend State Management

**Approach:** React Context API (simple, no external deps)

```typescript
// src/context/AppContext.tsx
interface AppState {
  slides: Slide[]
  selectedSlides: string[]
  canvasElements: CanvasElement[]
  isLoading: boolean
  error: string | null
}

const AppContext = createContext<AppState>(initialState)

// Usage in components:
const { slides, addSlide, removeSlide } = useContext(AppContext)
```

### Error Handling Strategy

1. **Network Errors:**
   - Retry logic (3 attempts with exponential backoff)
   - Fallback to cached data if available
   - Toast notification: "Connection lost. Retrying..."

2. **API Errors:**
   - Parse error response
   - Show user-friendly message
   - Log technical details to console

3. **Validation Errors:**
   - Inline form validation
   - Highlight invalid fields
   - Prevent submission until fixed

4. **Backend Errors:**
   - Backend returns `{error: string, details: object}`
   - Frontend displays `error` to user
   - Logs `details` for debugging

---

## Success Metrics

### Performance Targets

- **Page Load:** < 2 seconds (initial load)
- **Search Response:** < 500ms (slide library search)
- **AI Generation:** < 5 seconds (single slide)
- **Export Time:** < 3 seconds (5-slide deck)
- **Knowledge Graph Search:** < 800ms (semantic search)

### Quality Targets

- **Test Coverage:** > 80% (frontend unit tests)
- **Accessibility:** WCAG 2.1 AA compliance
- **Browser Support:** Chrome, Firefox, Safari, Edge (latest 2 versions)
- **Mobile Responsive:** Works on tablets (iPad+)

### User Experience Targets

- **Task Completion:** > 90% of users can generate deck in < 5 minutes
- **Error Rate:** < 5% of operations fail
- **User Satisfaction:** > 4.0/5.0 rating

---

## Risks & Mitigations

### Risk 1: Backend API Performance

**Risk:** Backend takes > 5 seconds to generate slides with Ollama
**Impact:** High - Poor UX
**Mitigation:**
- Add loading indicators with progress
- Optimize Ollama prompts
- Cache generated slides
- Consider Perplexity API fallback

### Risk 2: Large Slide Library Performance

**Risk:** Loading 1,104 slides causes browser slowdown
**Impact:** Medium - Laggy UI
**Mitigation:**
- Virtualized list (react-window)
- Lazy load thumbnails
- Pagination (50 slides per page)
- Server-side search filtering

### Risk 3: PPTX File Size

**Risk:** Large PPTX files (>50MB) fail to download
**Impact:** Medium - Export fails
**Mitigation:**
- Compress images in slides
- Stream large files (chunked transfer)
- Add download progress indicator
- Set max deck size (20 slides)

### Risk 4: Authentication Security

**Risk:** Basic auth insufficient for production
**Impact:** High - Security vulnerability
**Mitigation:**
- Phase 3: Basic auth (internal testing)
- Post-MVP: OAuth 2.0 with Foundever SSO
- HTTPS required for production
- JWT tokens with expiration

---

## Dependencies & Prerequisites

### External Services

- ✅ **Ollama** (localhost:11434) - AI content generation
- ✅ **FastAPI Backend** (localhost:8000) - API server
- ✅ **Knowledge Graph** - 844 nodes loaded
- ✅ **Slide Library** - 1,104 slides indexed

### Development Tools

- Node.js 18+
- npm or pnpm
- Python 3.11+ (backend)
- Docker (for deployment)

### Third-Party Libraries

**Frontend:**
- `react` - UI framework
- `@tldraw/tldraw` - Canvas component
- `pptxgenjs` - PowerPoint generation
- `shadcn/ui` - UI components
- `tailwindcss` - Styling
- `zustand` or `@tanstack/react-query` - State management
- `axios` - HTTP client

**Backend:** (Already installed)
- `fastapi` - API framework
- `python-pptx` - Slide generation
- `ollama` - LLM integration

---

## Open Questions

1. **Authentication:** Should we use Foundever SSO or build custom auth?
   - Recommendation: Basic auth for MVP, SSO post-launch

2. **Slide Preview Format:** PNG thumbnails or inline PPTX preview?
   - Recommendation: PNG (faster, lower bandwidth)

3. **Real-time Collaboration:** Is multi-user editing needed for MVP?
   - Recommendation: No - defer to Phase 4

4. **Mobile Support:** Should we optimize for phone screens?
   - Recommendation: Tablet+ only for MVP (slide editing needs space)

5. **Offline Mode:** Should library work without internet?
   - Recommendation: No - backend dependency required

---

## Next Steps

### Immediate Actions (This Week)

1. ✅ Create API client TypeScript types
2. ✅ Build `SlideLibraryBrowser` component
3. ✅ Wire `/api/library/search` endpoint
4. ✅ Test search → display → add to canvas flow

### Week 2-3 Actions

1. ✅ Implement AI content generator
2. ✅ Build Knowledge Graph search
3. ✅ Add variable replacement UI

### Week 4-5 Actions

1. ✅ Export functionality
2. ✅ UI polish and testing
3. ✅ Documentation
4. ✅ Production deployment

---

## Appendix

### Related Documents

- [TLDRAW_INTEGRATION_PLAN.md](./TLDRAW_INTEGRATION_PLAN.md) - Phase 3 sketch-to-slide (future)
- [2026-02-05-agentic-migration-plan.md](./2026-02-05-agentic-migration-plan.md) - CrewAI migration (parallel track)
- [CONSOLIDATION_COMPLETE.md](/home/willard/document_skills_mcp/CONSOLIDATION_COMPLETE.md) - Backend summary

### Glossary

- **TLDraw:** Infinite canvas library for visual editing
- **PPTXGenJS:** JavaScript library for PowerPoint generation
- **Knowledge Graph:** 844-node semantic network of slide relationships
- **MCP:** Model Context Protocol (Anthropic's AI integration standard)
- **Ollama:** Local LLM inference server
- **VL Model:** Vision-Language model for slide analysis

---

**Status:** Ready for implementation kickoff
**Owner:** Development Team
**Reviewer:** Product Lead
**Last Updated:** 2026-02-06
