package com.aging.controller;

import com.aging.common.Result;
import com.aging.dto.OverviewDTO;
import com.aging.service.DashboardService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/**
 * 大屏 KPI 接口
 */
@Tag(name = "01-大屏 KPI")
@RestController
@RequestMapping("/dashboard")
@RequiredArgsConstructor
public class DashboardController {

    private final DashboardService dashboardService;

    @Operation(summary = "顶部 KPI 概览", description = "最新年份全国：60+ 人口与占比、65+ 占比、老年抚养比、每千名老人机构床位数（派生）")
    @GetMapping("/overview")
    public Result<OverviewDTO> overview() {
        return Result.success(dashboardService.getOverview());
    }
}