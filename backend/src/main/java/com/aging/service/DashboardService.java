package com.aging.service;

import com.aging.dto.OverviewDTO;

/**
 * 大屏 KPI 服务
 */
public interface DashboardService {

    /**
     * 顶部 KPI 概览（最新年份全国指标 + 派生每千名老人床位数）
     */
    OverviewDTO getOverview();
}