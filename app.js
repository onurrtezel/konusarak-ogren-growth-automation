/* ============================================
   KONUŞARAK ÖĞREN — GROWTH AUTOMATION HUB
   Main Application Logic
   ============================================ */

(() => {
    'use strict';

    // ──── State ────
    const state = {
        currentView: 'dashboard',
        leads: [],
        filteredLeads: [],
        selectedLead: null,
        sortField: 'lead_score',
        sortDir: 'desc',
        currentPage: 1,
        perPage: 15,
        outreachTab: 'linkedin',
        outreachSelectedId: null,
    };

    // ──── Stage Labels ────
    const STAGE_LABELS = {
        new: 'Yeni',
        contacted: 'İletişime Geçildi',
        replied: 'Yanıtlandı',
        meeting: 'Toplantı',
        won: 'Kazanıldı'
    };

    const STAGE_ORDER = ['new', 'contacted', 'replied', 'meeting', 'won'];

    // ──── Avatar Colors ────
    const AVATAR_COLORS = [
        'linear-gradient(135deg, #818cf8, #6366f1)',
        'linear-gradient(135deg, #60a5fa, #3b82f6)',
        'linear-gradient(135deg, #22d3ee, #06b6d4)',
        'linear-gradient(135deg, #2dd4bf, #14b8a6)',
        'linear-gradient(135deg, #a78bfa, #8b5cf6)',
        'linear-gradient(135deg, #f472b6, #ec4899)',
        'linear-gradient(135deg, #fbbf24, #f59e0b)',
        'linear-gradient(135deg, #34d399, #10b981)',
    ];

    function getAvatarColor(id) {
        return AVATAR_COLORS[id % AVATAR_COLORS.length];
    }

    function getInitials(name) {
        if (!name) return '?';
        const parts = name.split(' ');
        return (parts[0]?.[0] || '') + (parts[parts.length - 1]?.[0] || '');
    }

    function getScoreClass(score) {
        if (score >= 70) return 'high';
        if (score >= 40) return 'medium';
        return 'low';
    }

    // ──── Initialize ────
    function init() {
        // Load data
        if (typeof LEADS_DATA !== 'undefined' && Array.isArray(LEADS_DATA)) {
            state.leads = LEADS_DATA;
        } else {
            state.leads = [];
            console.warn('LEADS_DATA not found. Make sure data.js is loaded.');
        }
        state.filteredLeads = [...state.leads];

        setupNavigation();
        setupGlobalSearch();
        setupModal();
        populateFilters();
        setupLeadFilters();
        setupSorting();
        setupOutreach();
        setupPipelineFilters();
        setupMenuToggle();

        renderDashboard();
        renderSidebarStats();
        showView('dashboard');
    }

    // ──── Navigation ────
    function setupNavigation() {
        document.querySelectorAll('.nav-item').forEach(item => {
            item.addEventListener('click', (e) => {
                e.preventDefault();
                const view = item.dataset.view;
                showView(view);
            });
        });
    }

    function showView(view) {
        state.currentView = view;

        // Update nav
        document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
        const activeNav = document.querySelector(`.nav-item[data-view="${view}"]`);
        if (activeNav) activeNav.classList.add('active');

        // Update views
        document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
        const activeView = document.getElementById(`view-${view}`);
        if (activeView) activeView.classList.add('active');

        // Update page title
        const titles = {
            dashboard: 'Dashboard',
            pipeline: 'Pipeline',
            leads: 'Lead Listesi',
            outreach: 'Outreach',
            workflow: 'Workflow'
        };
        document.getElementById('page-title').textContent = titles[view] || view;

        // Render view content
        switch (view) {
            case 'dashboard': renderDashboard(); break;
            case 'pipeline': renderPipeline(); break;
            case 'leads': renderLeadTable(); break;
            case 'outreach': renderOutreachList(); break;
            case 'workflow': animateWorkflow(); break;
        }
    }

    // ──── Menu Toggle (Mobile) ────
    function setupMenuToggle() {
        const toggle = document.getElementById('menu-toggle');
        const sidebar = document.getElementById('sidebar');
        if (toggle) {
            toggle.addEventListener('click', () => {
                sidebar.classList.toggle('open');
            });
        }
    }

    // ──── Global Search ────
    function setupGlobalSearch() {
        const input = document.getElementById('global-search');
        if (input) {
            input.addEventListener('input', (e) => {
                const q = e.target.value.toLowerCase().trim();
                if (q.length > 0) {
                    showView('leads');
                    document.getElementById('leads-search-input').value = q;
                    applyLeadFilters();
                }
            });
        }
    }

    // ──── Sidebar Stats ────
    function renderSidebarStats() {
        const leads = state.leads;
        document.getElementById('sidebar-total').textContent = leads.length;
        document.getElementById('sidebar-enriched').textContent = leads.filter(l => l.lead_score).length;
        document.getElementById('sidebar-contacted').textContent = leads.filter(l => l.pipeline_stage !== 'new').length;
    }

    // ═══════════════════════════
    // DASHBOARD VIEW
    // ═══════════════════════════
    function renderDashboard() {
        const leads = state.leads;
        if (!leads.length) return;

        // Stat cards
        document.getElementById('stat-val-total').textContent = leads.length;
        document.getElementById('stat-val-enriched').textContent = leads.filter(l => l.lead_score).length;
        document.getElementById('stat-val-messages').textContent = leads.filter(l => l.outreach).length * 5; // DM + Email + 3 followups
        const avgScore = Math.round(leads.reduce((s, l) => s + (l.lead_score || 0), 0) / leads.length);
        document.getElementById('stat-val-avg-score').textContent = avgScore;

        renderSectorChart();
        renderFunnelChart();
        renderScoreHistogram();
        renderEnglishHeatmap();
        renderTopLeads();
    }

    function renderSectorChart() {
        const sectors = {};
        state.leads.forEach(l => {
            const s = l.company_sector || 'Diğer';
            sectors[s] = (sectors[s] || 0) + 1;
        });

        const sorted = Object.entries(sectors).sort((a, b) => b[1] - a[1]);
        const max = sorted[0]?.[1] || 1;

        const container = document.getElementById('chart-sector-body');
        container.innerHTML = '<div class="bar-chart">' +
            sorted.map(([label, count]) => {
                const pct = Math.round((count / max) * 100);
                return `<div class="bar-item">
                    <span class="bar-label" title="${label}">${label}</span>
                    <div class="bar-track">
                        <div class="bar-fill" style="width: 0%" data-width="${pct}">
                            <span>${count}</span>
                        </div>
                    </div>
                </div>`;
            }).join('') +
            '</div>';

        // Animate bars
        requestAnimationFrame(() => {
            setTimeout(() => {
                container.querySelectorAll('.bar-fill').forEach(bar => {
                    bar.style.width = bar.dataset.width + '%';
                });
            }, 100);
        });
    }

    function renderFunnelChart() {
        const stages = {};
        STAGE_ORDER.forEach(s => stages[s] = 0);
        state.leads.forEach(l => {
            const s = l.pipeline_stage || 'new';
            stages[s] = (stages[s] || 0) + 1;
        });

        const total = state.leads.length || 1;
        const container = document.getElementById('chart-funnel-body');

        container.innerHTML = '<div class="funnel-chart">' +
            STAGE_ORDER.map(stage => {
                const count = stages[stage] || 0;
                const pct = Math.round((count / total) * 100);
                return `<div class="funnel-step">
                    <span class="funnel-dot ${stage}"></span>
                    <span class="funnel-name">${STAGE_LABELS[stage]}</span>
                    <div class="funnel-bar-wrapper">
                        <div class="funnel-bar ${stage}" style="width: 0%" data-width="${pct}"></div>
                    </div>
                    <span class="funnel-value">${count}</span>
                </div>`;
            }).join('') +
            '</div>';

        requestAnimationFrame(() => {
            setTimeout(() => {
                container.querySelectorAll('.funnel-bar').forEach(bar => {
                    bar.style.width = bar.dataset.width + '%';
                });
            }, 200);
        });
    }

    function renderScoreHistogram() {
        const buckets = [
            { label: '0-19', min: 0, max: 19, count: 0, color: '#f87171' },
            { label: '20-39', min: 20, max: 39, count: 0, color: '#fb923c' },
            { label: '40-59', min: 40, max: 59, count: 0, color: '#fbbf24' },
            { label: '60-79', min: 60, max: 79, count: 0, color: '#60a5fa' },
            { label: '80-100', min: 80, max: 100, count: 0, color: '#34d399' },
        ];

        state.leads.forEach(l => {
            const score = l.lead_score || 0;
            for (const b of buckets) {
                if (score >= b.min && score <= b.max) {
                    b.count++;
                    break;
                }
            }
        });

        const max = Math.max(...buckets.map(b => b.count), 1);
        const container = document.getElementById('chart-score-body');

        container.innerHTML = '<div class="histogram">' +
            buckets.map(b => {
                const heightPct = Math.max(Math.round((b.count / max) * 160), 4);
                return `<div class="histogram-bar">
                    <span class="histogram-count">${b.count}</span>
                    <div class="histogram-fill" style="height: 0px; background: ${b.color};" data-height="${heightPct}px" title="${b.label}: ${b.count} lead"></div>
                    <span class="histogram-label">${b.label}</span>
                </div>`;
            }).join('') +
            '</div>';

        requestAnimationFrame(() => {
            setTimeout(() => {
                container.querySelectorAll('.histogram-fill').forEach(bar => {
                    bar.style.height = bar.dataset.height;
                });
            }, 300);
        });
    }

    function renderEnglishHeatmap() {
        const scores = {};
        for (let i = 1; i <= 10; i++) scores[i] = 0;
        state.leads.forEach(l => {
            const s = l.english_need_score || 1;
            scores[s] = (scores[s] || 0) + 1;
        });

        const max = Math.max(...Object.values(scores), 1);
        const container = document.getElementById('chart-english-body');

        container.innerHTML = '<div class="heatmap">' +
            Object.entries(scores).map(([score, count]) => {
                const intensity = count / max;
                const r = Math.round(34 + intensity * (34 - 34));
                const g = Math.round(211 + intensity * (211 - 100));
                const b = Math.round(238 + intensity * (238 - 200));
                const alpha = 0.15 + intensity * 0.6;
                const bg = `rgba(34, 211, 238, ${alpha})`;
                return `<div class="heatmap-cell" style="background: ${bg};">
                    <span class="heatmap-score">${score}</span>
                    <span class="heatmap-count">${count} lead</span>
                </div>`;
            }).join('') +
            '</div>';
    }

    function renderTopLeads() {
        const top = [...state.leads]
            .sort((a, b) => (b.lead_score || 0) - (a.lead_score || 0))
            .slice(0, 8);

        const container = document.getElementById('top-leads-grid');
        container.innerHTML = top.map(lead => `
            <div class="top-lead-card" data-lead-id="${lead.id}">
                <div class="top-lead-avatar" style="background: ${getAvatarColor(lead.id)}">${getInitials(lead.full_name)}</div>
                <div class="top-lead-info">
                    <div class="top-lead-name">${lead.full_name}</div>
                    <div class="top-lead-company">${lead.company} · ${lead.title}</div>
                </div>
                <span class="top-lead-score">${lead.lead_score}</span>
            </div>
        `).join('');

        container.querySelectorAll('.top-lead-card').forEach(card => {
            card.addEventListener('click', () => openLeadModal(parseInt(card.dataset.leadId)));
        });
    }

    // ═══════════════════════════
    // PIPELINE VIEW (KANBAN)
    // ═══════════════════════════
    function setupPipelineFilters() {
        const sectorFilter = document.getElementById('pipeline-sector-filter');
        const scoreFilter = document.getElementById('pipeline-score-filter');
        if (sectorFilter) sectorFilter.addEventListener('change', renderPipeline);
        if (scoreFilter) scoreFilter.addEventListener('change', renderPipeline);
    }

    function renderPipeline() {
        const sectorVal = document.getElementById('pipeline-sector-filter')?.value || '';
        const scoreVal = parseInt(document.getElementById('pipeline-score-filter')?.value) || 0;

        let filtered = state.leads;
        if (sectorVal) filtered = filtered.filter(l => l.company_sector === sectorVal);
        if (scoreVal) filtered = filtered.filter(l => (l.lead_score || 0) >= scoreVal);

        STAGE_ORDER.forEach(stage => {
            const stageLeads = filtered.filter(l => (l.pipeline_stage || 'new') === stage);
            const container = document.getElementById(`cards-${stage}`);
            const countEl = document.getElementById(`count-${stage}`);

            if (countEl) countEl.textContent = stageLeads.length;

            if (container) {
                container.innerHTML = stageLeads
                    .sort((a, b) => (b.lead_score || 0) - (a.lead_score || 0))
                    .map((lead, i) => `
                        <div class="kanban-card" data-lead-id="${lead.id}" style="animation-delay: ${i * 0.03}s">
                            <div class="kanban-card-header">
                                <div class="kanban-card-avatar" style="background: ${getAvatarColor(lead.id)}">${getInitials(lead.full_name)}</div>
                                <div>
                                    <div class="kanban-card-name">${lead.full_name}</div>
                                    <div class="kanban-card-title">${lead.title}</div>
                                </div>
                            </div>
                            <div class="kanban-card-company">${lead.company}</div>
                            <div class="kanban-card-footer">
                                <span class="kanban-card-score">${lead.lead_score}</span>
                                <div class="kanban-card-tags">
                                    ${(lead.tags || []).slice(0, 2).map(t => `<span class="kanban-tag">${t}</span>`).join('')}
                                </div>
                            </div>
                        </div>
                    `).join('');

                container.querySelectorAll('.kanban-card').forEach(card => {
                    card.addEventListener('click', () => openLeadModal(parseInt(card.dataset.leadId)));
                });
            }
        });
    }

    // ═══════════════════════════
    // LEADS TABLE VIEW
    // ═══════════════════════════
    function populateFilters() {
        // Sectors
        const sectors = [...new Set(state.leads.map(l => l.company_sector).filter(Boolean))].sort();
        const sectorSelects = [document.getElementById('filter-sector'), document.getElementById('pipeline-sector-filter')];
        sectorSelects.forEach(sel => {
            if (!sel) return;
            const currentVal = sel.value;
            const defaultOpt = sel.querySelector('option');
            sel.innerHTML = '';
            if (defaultOpt) sel.appendChild(defaultOpt);
            sectors.forEach(s => {
                const opt = document.createElement('option');
                opt.value = s;
                opt.textContent = s;
                sel.appendChild(opt);
            });
            sel.value = currentVal;
        });

        // Cities
        const cities = [...new Set(state.leads.map(l => l.city).filter(Boolean))].sort();
        const citySelect = document.getElementById('filter-city');
        if (citySelect) {
            cities.forEach(c => {
                const opt = document.createElement('option');
                opt.value = c;
                opt.textContent = c;
                citySelect.appendChild(opt);
            });
        }
    }

    function setupLeadFilters() {
        const ids = ['leads-search-input', 'filter-sector', 'filter-city', 'filter-seniority', 'filter-stage'];
        ids.forEach(id => {
            const el = document.getElementById(id);
            if (el) el.addEventListener(el.type === 'text' ? 'input' : 'change', () => {
                state.currentPage = 1;
                applyLeadFilters();
            });
        });
    }

    function applyLeadFilters() {
        const search = (document.getElementById('leads-search-input')?.value || '').toLowerCase().trim();
        const sector = document.getElementById('filter-sector')?.value || '';
        const city = document.getElementById('filter-city')?.value || '';
        const seniority = document.getElementById('filter-seniority')?.value || '';
        const stage = document.getElementById('filter-stage')?.value || '';

        state.filteredLeads = state.leads.filter(l => {
            if (search) {
                const haystack = `${l.full_name} ${l.company} ${l.title} ${l.email || ''} ${l.company_sector || ''}`.toLowerCase();
                if (!haystack.includes(search)) return false;
            }
            if (sector && l.company_sector !== sector) return false;
            if (city && l.city !== city) return false;
            if (seniority && l.seniority !== seniority) return false;
            if (stage && l.pipeline_stage !== stage) return false;
            return true;
        });

        applySorting();
        renderLeadTable();
    }

    function setupSorting() {
        document.querySelectorAll('.leads-table th.sortable').forEach(th => {
            th.addEventListener('click', () => {
                const field = th.dataset.sort;
                if (state.sortField === field) {
                    state.sortDir = state.sortDir === 'asc' ? 'desc' : 'asc';
                } else {
                    state.sortField = field;
                    state.sortDir = 'desc';
                }

                // Update visual
                document.querySelectorAll('.leads-table th.sortable').forEach(t => {
                    t.classList.remove('asc', 'desc');
                });
                th.classList.add(state.sortDir);

                state.currentPage = 1;
                applySorting();
                renderLeadTable();
            });
        });
    }

    function applySorting() {
        const field = state.sortField;
        const dir = state.sortDir === 'asc' ? 1 : -1;

        state.filteredLeads.sort((a, b) => {
            let va = a[field], vb = b[field];
            if (typeof va === 'string') va = va.toLowerCase();
            if (typeof vb === 'string') vb = vb.toLowerCase();
            if (va < vb) return -1 * dir;
            if (va > vb) return 1 * dir;
            return 0;
        });
    }

    function renderLeadTable() {
        const leads = state.filteredLeads;
        const start = (state.currentPage - 1) * state.perPage;
        const end = start + state.perPage;
        const page = leads.slice(start, end);

        const tbody = document.getElementById('leads-tbody');
        if (!tbody) return;

        tbody.innerHTML = page.map(lead => {
            const engDots = Array.from({ length: 10 }, (_, i) =>
                `<span class="eng-dot ${i < (lead.english_need_score || 0) ? 'filled' : ''}"></span>`
            ).join('');

            return `<tr data-lead-id="${lead.id}">
                <td><span class="score-badge ${getScoreClass(lead.lead_score)}">${lead.lead_score}</span></td>
                <td>
                    <div class="lead-name-cell">
                        <div class="lead-avatar-sm" style="background: ${getAvatarColor(lead.id)}">${getInitials(lead.full_name)}</div>
                        <span class="lead-name-text">${lead.full_name}</span>
                    </div>
                </td>
                <td class="lead-title-cell" title="${lead.title}">${lead.title}</td>
                <td class="lead-company-cell">${lead.company}</td>
                <td class="lead-sector-cell">${lead.company_sector || '—'}</td>
                <td>
                    <div class="eng-dots">${engDots}<span class="eng-score-num">${lead.english_need_score || 0}</span></div>
                </td>
                <td>
                    <span class="stage-badge ${lead.pipeline_stage || 'new'}">
                        <span class="stage-badge-dot"></span>
                        ${STAGE_LABELS[lead.pipeline_stage || 'new']}
                    </span>
                </td>
                <td>
                    <div class="action-btns">
                        <button class="action-btn btn-view-lead" title="Detay">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                                <circle cx="12" cy="12" r="3"/>
                            </svg>
                        </button>
                        <button class="action-btn btn-outreach-lead" title="Outreach">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/>
                            </svg>
                        </button>
                    </div>
                </td>
            </tr>`;
        }).join('');

        // Event listeners
        tbody.querySelectorAll('tr').forEach(row => {
            const id = parseInt(row.dataset.leadId);
            row.querySelector('.btn-view-lead')?.addEventListener('click', (e) => {
                e.stopPropagation();
                openLeadModal(id);
            });
            row.querySelector('.btn-outreach-lead')?.addEventListener('click', (e) => {
                e.stopPropagation();
                showView('outreach');
                selectOutreachLead(id);
            });
            row.addEventListener('click', () => openLeadModal(id));
        });

        // Pagination
        renderPagination(leads.length);
    }

    function renderPagination(total) {
        const totalPages = Math.ceil(total / state.perPage);
        const info = document.getElementById('pagination-info');
        const controls = document.getElementById('pagination-controls');

        if (info) {
            const start = (state.currentPage - 1) * state.perPage + 1;
            const end = Math.min(state.currentPage * state.perPage, total);
            info.textContent = total > 0
                ? `${start}–${end} / ${total} lead gösteriliyor`
                : 'Sonuç bulunamadı';
        }

        if (controls) {
            let html = '';

            // Prev
            html += `<button class="pagination-btn" ${state.currentPage === 1 ? 'disabled' : ''} data-page="${state.currentPage - 1}">‹</button>`;

            // Pages
            const maxButtons = 5;
            let startPage = Math.max(1, state.currentPage - Math.floor(maxButtons / 2));
            let endPage = Math.min(totalPages, startPage + maxButtons - 1);
            if (endPage - startPage < maxButtons - 1) {
                startPage = Math.max(1, endPage - maxButtons + 1);
            }

            for (let p = startPage; p <= endPage; p++) {
                html += `<button class="pagination-btn ${p === state.currentPage ? 'active' : ''}" data-page="${p}">${p}</button>`;
            }

            // Next
            html += `<button class="pagination-btn" ${state.currentPage === totalPages || totalPages === 0 ? 'disabled' : ''} data-page="${state.currentPage + 1}">›</button>`;

            controls.innerHTML = html;

            controls.querySelectorAll('.pagination-btn').forEach(btn => {
                btn.addEventListener('click', () => {
                    const page = parseInt(btn.dataset.page);
                    if (!isNaN(page) && page >= 1 && page <= totalPages) {
                        state.currentPage = page;
                        renderLeadTable();
                        // Scroll to top of table
                        document.getElementById('leads-table')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
                    }
                });
            });
        }
    }

    // ═══════════════════════════
    // OUTREACH VIEW
    // ═══════════════════════════
    function setupOutreach() {
        // Tab switching
        document.querySelectorAll('.outreach-tab').forEach(tab => {
            tab.addEventListener('click', () => {
                document.querySelectorAll('.outreach-tab').forEach(t => t.classList.remove('active'));
                tab.classList.add('active');
                state.outreachTab = tab.dataset.tab;
                if (state.outreachSelectedId) {
                    renderOutreachContent(state.outreachSelectedId);
                }
            });
        });

        // Search
        const searchInput = document.getElementById('outreach-search');
        if (searchInput) {
            searchInput.addEventListener('input', () => renderOutreachList());
        }
    }

    function renderOutreachList() {
        const search = (document.getElementById('outreach-search')?.value || '').toLowerCase().trim();
        let leads = state.leads.filter(l => l.outreach);

        if (search) {
            leads = leads.filter(l => {
                const haystack = `${l.full_name} ${l.company}`.toLowerCase();
                return haystack.includes(search);
            });
        }

        // Sort by lead score descending
        leads.sort((a, b) => (b.lead_score || 0) - (a.lead_score || 0));

        const container = document.getElementById('outreach-lead-items');
        if (!container) return;

        container.innerHTML = leads.map(lead => `
            <div class="outreach-lead-item ${state.outreachSelectedId === lead.id ? 'active' : ''}" data-lead-id="${lead.id}">
                <div class="lead-avatar-sm" style="background: ${getAvatarColor(lead.id)}">${getInitials(lead.full_name)}</div>
                <div class="outreach-lead-item-info">
                    <div class="outreach-lead-item-name">${lead.full_name}</div>
                    <div class="outreach-lead-item-company">${lead.company}</div>
                </div>
            </div>
        `).join('');

        container.querySelectorAll('.outreach-lead-item').forEach(item => {
            item.addEventListener('click', () => {
                selectOutreachLead(parseInt(item.dataset.leadId));
            });
        });
    }

    function selectOutreachLead(id) {
        state.outreachSelectedId = id;

        // Update sidebar active state
        document.querySelectorAll('.outreach-lead-item').forEach(item => {
            item.classList.toggle('active', parseInt(item.dataset.leadId) === id);
        });

        // Show detail panel
        document.getElementById('outreach-empty')?.classList.add('hidden');
        document.getElementById('outreach-detail')?.classList.remove('hidden');

        // Render header
        const lead = state.leads.find(l => l.id === id);
        if (!lead) return;

        const header = document.getElementById('outreach-lead-header');
        if (header) {
            header.innerHTML = `
                <div class="outreach-lead-header-avatar" style="background: ${getAvatarColor(lead.id)}">${getInitials(lead.full_name)}</div>
                <div class="outreach-lead-header-info">
                    <h3>${lead.full_name}</h3>
                    <p>${lead.title} @ ${lead.company}</p>
                    <div class="olh-meta">
                        <span>📊 Score: ${lead.lead_score}</span>
                        <span>🌐 İng. İhtiyaç: ${lead.english_need_score}/10</span>
                        <span>🏢 ${lead.company_sector}</span>
                    </div>
                </div>
            `;
        }

        renderOutreachContent(id);
    }

    function renderOutreachContent(id) {
        const lead = state.leads.find(l => l.id === id);
        if (!lead || !lead.outreach) return;

        const area = document.getElementById('outreach-message-area');
        if (!area) return;

        const tab = state.outreachTab;

        if (tab === 'linkedin') {
            area.innerHTML = `
                <div class="message-block">
                    <div class="message-block-header">
                        <span class="message-block-title">
                            <span class="channel-icon linkedin">
                                <svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor">
                                    <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
                                </svg>
                            </span>
                            LinkedIn DM
                        </span>
                        <button class="message-block-copy" onclick="copyToClipboard(this, \`${escapeForTemplate(lead.outreach.linkedin_dm)}\`)">Kopyala</button>
                    </div>
                    <div class="message-text">${lead.outreach.linkedin_dm}</div>
                </div>
                <div style="padding: 12px 16px; background: var(--surface-2); border-radius: 8px; border: 1px dashed var(--glass-border);">
                    <p style="font-size: 0.8rem; color: var(--text-tertiary); margin-bottom: 8px;">💡 <strong style="color: var(--text-secondary);">Outreach Angle:</strong></p>
                    <p style="font-size: 0.85rem; color: var(--text-secondary);">${lead.outreach_angle || '—'}</p>
                </div>
            `;
        } else if (tab === 'email') {
            const email = lead.outreach.cold_email || {};
            area.innerHTML = `
                <div class="message-block">
                    <div class="message-block-header">
                        <span class="message-block-title">
                            <span class="channel-icon email">
                                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                    <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                                    <polyline points="22,6 12,13 2,6"/>
                                </svg>
                            </span>
                            Cold Email
                        </span>
                        <button class="message-block-copy" onclick="copyToClipboard(this, \`${escapeForTemplate(email.body || '')}\`)">Kopyala</button>
                    </div>
                    <div class="email-subject"><strong>Konu:</strong> ${email.subject || '—'}</div>
                    <div class="message-text">${email.body || '—'}</div>
                </div>
                ${lead.email ? `
                <div style="padding: 12px 16px; background: var(--surface-2); border-radius: 8px; border: 1px dashed var(--glass-border);">
                    <p style="font-size: 0.8rem; color: var(--text-tertiary);">📧 <strong style="color: var(--text-secondary);">Gönderilecek:</strong> <span style="color: var(--accent-indigo);">${lead.email}</span></p>
                </div>
                ` : ''}
            `;
        } else if (tab === 'sequence') {
            const seq = lead.outreach.followup_sequence || [];
            area.innerHTML = `
                <div class="sequence-timeline">
                    ${seq.map((step, i) => `
                        <div class="sequence-step">
                            <div class="sequence-step-header">
                                <span class="sequence-day-badge">Gün ${step.day}</span>
                                <span class="sequence-channel-badge">${step.channel === 'linkedin' ? 'LinkedIn' : step.channel === 'email' ? 'Email' : step.channel}</span>
                            </div>
                            <div class="sequence-message">${step.message}</div>
                        </div>
                    `).join('')}
                </div>
            `;
        }
    }

    function escapeForTemplate(str) {
        if (!str) return '';
        return str.replace(/`/g, '\\`').replace(/\$/g, '\\$').replace(/\\/g, '\\\\');
    }

    // ═══════════════════════════
    // WORKFLOW VIEW
    // ═══════════════════════════
    function animateWorkflow() {
        // Update lead count
        const countEl = document.getElementById('wf-leads-count');
        if (countEl) countEl.textContent = `${state.leads.length} lead`;

        // Animate steps sequentially
        const steps = document.querySelectorAll('.workflow-step');
        steps.forEach((step, i) => {
            step.style.animationDelay = `${i * 0.15}s`;
        });
    }

    // ═══════════════════════════
    // LEAD MODAL
    // ═══════════════════════════
    function setupModal() {
        const overlay = document.getElementById('lead-modal-overlay');
        const closeBtn = document.getElementById('modal-close');

        if (closeBtn) closeBtn.addEventListener('click', closeModal);
        if (overlay) overlay.addEventListener('click', (e) => {
            if (e.target === overlay) closeModal();
        });

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') closeModal();
        });
    }

    function openLeadModal(id) {
        const lead = state.leads.find(l => l.id === id);
        if (!lead) return;

        const content = document.getElementById('modal-content');
        if (!content) return;

        content.innerHTML = `
            <div class="modal-lead-profile">
                <div class="modal-lead-avatar" style="background: ${getAvatarColor(lead.id)}">${getInitials(lead.full_name)}</div>
                <div>
                    <div class="modal-lead-name">${lead.full_name}</div>
                    <div class="modal-lead-title">${lead.title}</div>
                    <div class="modal-lead-company">${lead.company}</div>
                </div>
            </div>

            <div class="modal-section">
                <div class="modal-section-title">Temel Bilgiler</div>
                <div class="modal-detail-grid">
                    <div class="modal-detail-item">
                        <div class="modal-detail-label">Lead Score</div>
                        <div class="modal-detail-value"><span class="score-badge ${getScoreClass(lead.lead_score)}">${lead.lead_score}</span></div>
                    </div>
                    <div class="modal-detail-item">
                        <div class="modal-detail-label">İngilizce İhtiyaç</div>
                        <div class="modal-detail-value" style="color: var(--accent-cyan)">${lead.english_need_score}/10</div>
                    </div>
                    <div class="modal-detail-item">
                        <div class="modal-detail-label">Sektör</div>
                        <div class="modal-detail-value">${lead.company_sector || '—'}</div>
                    </div>
                    <div class="modal-detail-item">
                        <div class="modal-detail-label">Şirket Büyüklüğü</div>
                        <div class="modal-detail-value">${lead.company_size || '—'} (${lead.employee_count || '?'})</div>
                    </div>
                    <div class="modal-detail-item">
                        <div class="modal-detail-label">Şehir</div>
                        <div class="modal-detail-value">${lead.city || '—'}</div>
                    </div>
                    <div class="modal-detail-item">
                        <div class="modal-detail-label">Pipeline Aşama</div>
                        <div class="modal-detail-value">
                            <span class="stage-badge ${lead.pipeline_stage || 'new'}">
                                <span class="stage-badge-dot"></span>
                                ${STAGE_LABELS[lead.pipeline_stage || 'new']}
                            </span>
                        </div>
                    </div>
                </div>
            </div>

            ${lead.english_need_reason ? `
            <div class="modal-section">
                <div class="modal-section-title">İngilizce İhtiyaç Analizi</div>
                <p style="font-size: 0.85rem; color: var(--text-secondary); line-height: 1.6;">${lead.english_need_reason}</p>
            </div>
            ` : ''}

            ${lead.pain_points && lead.pain_points.length ? `
            <div class="modal-section">
                <div class="modal-section-title">Pain Points</div>
                <ul class="modal-pain-points">
                    ${lead.pain_points.map(p => `<li>${p}</li>`).join('')}
                </ul>
            </div>
            ` : ''}

            ${lead.outreach_angle ? `
            <div class="modal-section">
                <div class="modal-section-title">Outreach Angle</div>
                <p style="font-size: 0.85rem; color: var(--accent-indigo); line-height: 1.6;">${lead.outreach_angle}</p>
            </div>
            ` : ''}

            ${lead.tags && lead.tags.length ? `
            <div class="modal-section">
                <div class="modal-section-title">Etiketler</div>
                <div class="modal-tags">
                    ${lead.tags.map(t => `<span class="modal-tag">${t}</span>`).join('')}
                </div>
            </div>
            ` : ''}

            <div class="modal-section">
                <div class="modal-section-title">İletişim</div>
                <div class="modal-links">
                    ${lead.linkedin_url ? `
                    <a href="${lead.linkedin_url}" target="_blank" class="modal-link linkedin">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 01-2.063-2.065 2.064 2.064 0 112.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"/>
                        </svg>
                        LinkedIn
                    </a>
                    ` : ''}
                    ${lead.email ? `
                    <a href="mailto:${lead.email}" class="modal-link email">
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                            <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
                            <polyline points="22,6 12,13 2,6"/>
                        </svg>
                        ${lead.email}
                    </a>
                    ` : ''}
                </div>
            </div>

            <div class="modal-cta-row">
                <button class="modal-cta primary" onclick="document.getElementById('lead-modal-overlay').classList.add('hidden'); window.App?.goToOutreach?.(${lead.id});">
                    💬 Outreach Gör
                </button>
                <button class="modal-cta secondary" onclick="document.getElementById('lead-modal-overlay').classList.add('hidden');">
                    Kapat
                </button>
            </div>
        `;

        document.getElementById('lead-modal-overlay').classList.remove('hidden');
    }

    function closeModal() {
        document.getElementById('lead-modal-overlay')?.classList.add('hidden');
    }

    // ──── Toast Notifications ────
    function showToast(message, type = 'info') {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `<span class="toast-text">${message}</span>`;
        container.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(10px)';
            toast.style.transition = 'all 0.3s ease';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    }

    // ──── Global Functions ────
    window.copyToClipboard = function (btn, text) {
        navigator.clipboard.writeText(text).then(() => {
            const original = btn.textContent;
            btn.textContent = '✓ Kopyalandı';
            btn.style.color = 'var(--accent-green)';
            setTimeout(() => {
                btn.textContent = original;
                btn.style.color = '';
            }, 1500);
        }).catch(() => {
            showToast('Kopyalama başarısız', 'info');
        });
    };

    window.App = {
        goToOutreach: (id) => {
            showView('outreach');
            setTimeout(() => selectOutreachLead(id), 100);
        }
    };

    // ──── Run Pipeline Button ────
    const pipelineBtn = document.getElementById('btn-run-pipeline');
    if (pipelineBtn) {
        pipelineBtn.addEventListener('click', () => {
            showView('workflow');
            showToast('Pipeline başarıyla çalıştı! ✅', 'success');
        });
    }

    // ──── Init ────
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
