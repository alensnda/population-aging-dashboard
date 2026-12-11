package com.aging.service.impl;

import com.aging.dto.OverviewDTO;
import com.aging.entity.FactAgingIndicator;
import com.aging.entity.FactPensionLifeexp;
import com.aging.mapper.FactAgingIndicatorMapper;
import com.aging.mapper.FactPensionLifeexpMapper;
import com.aging.service.DashboardService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.math.BigDecimal;
import java.math.RoundingMode;

/**
 * 大屏 KPI 服务实现
 */
@Service
@RequiredArgsConstructor
public class DashboardServiceImpl implements DashboardService {

    private final FactAgingIndicatorMapper agingIndicatorMapper;
    private final FactPensionLifeexpMapper pensionLifeexpMapper;

    @Override
    public OverviewDTO getOverview() {
        // 1. 取最新年份的全国老龄化指标行（adcode=0）
        FactAgingIndicator indicator = agingIndicatorMapper.selectOne(
                new LambdaQueryWrapper<FactAgingIndicator>()
                        .eq(FactAgingIndicator::getRegionAdcode, 0L)
                        .orderByDesc(FactAgingIndicator::getYear)
                        .last("LIMIT 1"));
        if (indicator == null) {
            return null;
        }

        // 2. 取同年份全国老年抚养比（来自养老服务与保障年度表，2025=23.10）
        FactPensionLifeexp pension = pensionLifeexpMapper.selectOne(
                new LambdaQueryWrapper<FactPensionLifeexp>()
                        .eq(FactPensionLifeexp::getYear, indicator.getYear())
                        .last("LIMIT 1"));

        // 3. 派生每千名老人机构床位数 = 养老床位（万张）×10^7 ÷ 60+ 人口
        BigDecimal bedsPer1000 = null;
        if (pension != null && pension.getCareBeds10k() != null
                && indicator.getPop60Plus() != null && indicator.getPop60Plus() > 0) {
            bedsPer1000 = pension.getCareBeds10k()
                    .multiply(new BigDecimal("10000000"))
                    .divide(BigDecimal.valueOf(indicator.getPop60Plus()), 2, RoundingMode.HALF_UP);
        }

        return OverviewDTO.builder()
                .year(indicator.getYear())
                .pop60Plus(indicator.getPop60Plus())
                .pct60Plus(indicator.getPct60Plus())
                .pct65Plus(indicator.getPct65Plus())
                .depOld(pension == null ? null : pension.getElderlyDepRatio())
                .bedsPer1000(bedsPer1000)
                .build();
    }
}