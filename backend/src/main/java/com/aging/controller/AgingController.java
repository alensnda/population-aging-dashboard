package com.aging.controller;

import com.aging.common.Result;
import com.aging.dto.MapDTO;
import com.aging.dto.PressureRankDTO;
import com.aging.dto.PyramidDTO;
import com.aging.dto.RankDTO;
import com.aging.dto.SupplyDemandDTO;
import com.aging.dto.TrendDTO;
import com.aging.dto.UrbanRuralDTO;
import com.aging.service.AgingService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

/**
 * 老龄化图表数据接口
 */
@Tag(name = "02-老龄化图表数据")
@RestController
@RequestMapping("/aging")
@RequiredArgsConstructor
public class AgingController {

    private final AgingService agingService;

    @Operation(summary = "全国老龄化趋势", description = "2008—2025 全国 60+/65+ 人口与占比；抚养比无年度数据返回 null")
    @GetMapping("/trend")
    public Result<List<TrendDTO>> trend() {
        return Result.success(agingService.getTrend());
    }

    @Operation(summary = "分省老龄化排行", description = "按 60+ 占比排序，limit 夹取 1..31")
    @GetMapping("/rank")
    public Result<List<RankDTO>> rank(
            @RequestParam(defaultValue = "2020") Integer year,
            @RequestParam(defaultValue = "desc") String order,
            @RequestParam(defaultValue = "10") Integer limit) {
        return Result.success(agingService.getProvinceRank(year, order, limit));
    }

    @Operation(summary = "人口金字塔", description = "分年龄×性别（22 组）；region=0 全国，2010 六普（2020 无省级单岁数据）")
    @GetMapping("/pyramid")
    public Result<PyramidDTO> pyramid(
            @RequestParam(defaultValue = "0") Long region,
            @RequestParam(defaultValue = "2010") Integer year) {
        return Result.success(agingService.getPyramid(region, year));
    }

    @Operation(summary = "分省地图数据", description = "2010/2020 分省老龄化指标（不含全国行）")
    @GetMapping("/map")
    public Result<List<MapDTO>> map(@RequestParam(defaultValue = "2020") Integer year) {
        return Result.success(agingService.getProvinceMap(year));
    }

    @Operation(summary = "养老供需散点", description = "2020 分省：老龄化率 × 每千名老人床位数 × 压力指数；其他年份返回空数组")
    @GetMapping("/supply-demand")
    public Result<List<SupplyDemandDTO>> supplyDemand(
            @RequestParam(defaultValue = "2020") Integer year) {
        return Result.success(agingService.getSupplyDemand(year));
    }

    @Operation(summary = "城乡老龄化对比", description = "方案 B：全国 2010↔2020 对比 + 2010 分省城乡明细")
    @GetMapping("/urban-rural")
    public Result<UrbanRuralDTO> urbanRural() {
        return Result.success(agingService.getUrbanRural());
    }

    @Operation(summary = "养老压力指数排行", description = "按熵权-TOPSIS 压力指数降序，rank 从 1 开始")
    @GetMapping("/pressure-rank")
    public Result<List<PressureRankDTO>> pressureRank(
            @RequestParam(defaultValue = "2020") Integer year,
            @RequestParam(defaultValue = "10") Integer limit) {
        return Result.success(agingService.getPressureRank(year, limit));
    }
}