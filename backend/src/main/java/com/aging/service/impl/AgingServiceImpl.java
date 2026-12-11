package com.aging.service.impl;

import com.aging.dto.MapDTO;
import com.aging.dto.PressureRankDTO;
import com.aging.dto.PyramidDTO;
import com.aging.dto.PyramidGroupDTO;
import com.aging.dto.RankDTO;
import com.aging.dto.SupplyDemandDTO;
import com.aging.dto.TrendDTO;
import com.aging.dto.UrbanRuralDTO;
import com.aging.dto.UrbanRuralRowDTO;
import com.aging.entity.DimAgeGroup;
import com.aging.entity.FactAgingIndicator;
import com.aging.entity.FactAgingPressure;
import com.aging.entity.FactPopulationAge;
import com.aging.entity.FactUrbanRuralAging;
import com.aging.mapper.DimAgeGroupMapper;
import com.aging.mapper.FactAgingIndicatorMapper;
import com.aging.mapper.FactAgingPressureMapper;
import com.aging.mapper.FactPopulationAgeMapper;
import com.aging.mapper.FactUrbanRuralAgingMapper;
import com.aging.service.AgingService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 老龄化图表数据服务实现
 */
@Service
@RequiredArgsConstructor
public class AgingServiceImpl implements AgingService {

    /** 全国行政区划代码 */
    private static final long NATIONAL_ADCODE = 0L;

    /** 排行最大条数（31 省） */
    private static final int MAX_LIMIT = 31;

    private final FactAgingIndicatorMapper agingIndicatorMapper;
    private final FactPopulationAgeMapper populationAgeMapper;
    private final DimAgeGroupMapper ageGroupMapper;
    private final FactAgingPressureMapper agingPressureMapper;
    private final FactUrbanRuralAgingMapper urbanRuralAgingMapper;

    @Override
    public List<TrendDTO> getTrend() {
        // 全国年度序列 2008—2025（抚养比年度无数据，保持 null 由前端断点留空）
        List<FactAgingIndicator> rows = agingIndicatorMapper.selectList(
                new LambdaQueryWrapper<FactAgingIndicator>()
                        .eq(FactAgingIndicator::getRegionAdcode, NATIONAL_ADCODE)
                        .orderByAsc(FactAgingIndicator::getYear));
        return rows.stream()
                .map(row -> TrendDTO.builder()
                        .year(row.getYear())
                        .pop60Plus(row.getPop60Plus())
                        .pop65Plus(row.getPop65Plus())
                        .pct60Plus(row.getPct60Plus())
                        .pct65Plus(row.getPct65Plus())
                        .depOld(row.getDepOld())
                        .depTotal(row.getDepTotal())
                        .build())
                .toList();
    }

    @Override
    public List<RankDTO> getProvinceRank(Integer year, String order, Integer limit) {
        int size = clampLimit(limit);
        boolean isAsc = "asc".equalsIgnoreCase(order);
        List<FactAgingIndicator> rows = agingIndicatorMapper.selectList(
                new LambdaQueryWrapper<FactAgingIndicator>()
                        .ne(FactAgingIndicator::getRegionAdcode, NATIONAL_ADCODE)
                        .eq(FactAgingIndicator::getYear, year)
                        .orderBy(true, isAsc, FactAgingIndicator::getPct60Plus)
                        .last("LIMIT " + size));
        return rows.stream()
                .map(row -> RankDTO.builder()
                        .adcode(row.getRegionAdcode())
                        .regionName(row.getRegionName())
                        .pct60Plus(row.getPct60Plus())
                        .pct65Plus(row.getPct65Plus())
                        .depOld(row.getDepOld())
                        .pop60Plus(row.getPop60Plus())
                        .build())
                .toList();
    }

    @Override
    public PyramidDTO getPyramid(Long region, Integer year) {
        // 1. 取该地区该年份「合计」口径的男女分年龄人口（排除 age_group='合计' 的总人口行）
        List<FactPopulationAge> rows = populationAgeMapper.selectList(
                new LambdaQueryWrapper<FactPopulationAge>()
                        .eq(FactPopulationAge::getRegionAdcode, region)
                        .eq(FactPopulationAge::getYear, year)
                        .eq(FactPopulationAge::getUrbanRural, "合计")
                        .ne(FactPopulationAge::getAgeGroup, "合计")
                        .in(FactPopulationAge::getGender, "男", "女"));

        // 2. 年龄组维表（22 组，按下界升序）
        List<DimAgeGroup> ageGroups = ageGroupMapper.selectList(
                new LambdaQueryWrapper<DimAgeGroup>()
                        .orderByAsc(DimAgeGroup::getAgeLower));

        // 3. 按「年龄标签 + 性别」建立人口索引
        Map<String, Long> maleMap = new HashMap<>();
        Map<String, Long> femaleMap = new HashMap<>();
        String regionName = null;
        for (FactPopulationAge row : rows) {
            if (regionName == null) {
                regionName = row.getRegionName();
            }
            if ("男".equals(row.getGender())) {
                maleMap.put(row.getAgeGroup(), row.getPopulation());
            } else {
                femaleMap.put(row.getAgeGroup(), row.getPopulation());
            }
        }

        // 4. 组装 22 组（无数据的组返回 null，不填补）
        List<PyramidGroupDTO> groups = ageGroups.stream()
                .map(age -> PyramidGroupDTO.builder()
                        .ageCode(age.getAgeCode())
                        .ageLabel(age.getAgeLabel())
                        .ageLower(age.getAgeLower())
                        .male(maleMap.get(age.getAgeLabel()))
                        .female(femaleMap.get(age.getAgeLabel()))
                        .build())
                .toList();

        return PyramidDTO.builder()
                .region(region)
                .regionName(regionName)
                .year(year)
                .groups(groups)
                .build();
    }

    @Override
    public List<MapDTO> getProvinceMap(Integer year) {
        List<FactAgingIndicator> rows = agingIndicatorMapper.selectList(
                new LambdaQueryWrapper<FactAgingIndicator>()
                        .ne(FactAgingIndicator::getRegionAdcode, NATIONAL_ADCODE)
                        .eq(FactAgingIndicator::getYear, year)
                        .orderByAsc(FactAgingIndicator::getRegionAdcode));
        return rows.stream()
                .map(row -> MapDTO.builder()
                        .adcode(row.getRegionAdcode())
                        .regionName(row.getRegionName())
                        .pct60Plus(row.getPct60Plus())
                        .pct65Plus(row.getPct65Plus())
                        .pop60Plus(row.getPop60Plus())
                        .pop65Plus(row.getPop65Plus())
                        .build())
                .toList();
    }

    @Override
    public List<SupplyDemandDTO> getSupplyDemand(Integer year) {
        // 仅 2020 有压力指数数据，其他年份自然返回空数组
        List<FactAgingPressure> rows = agingPressureMapper.selectList(
                new LambdaQueryWrapper<FactAgingPressure>()
                        .eq(FactAgingPressure::getYear, year)
                        .orderByAsc(FactAgingPressure::getRegionAdcode));
        return rows.stream()
                .map(row -> SupplyDemandDTO.builder()
                        .adcode(row.getRegionAdcode())
                        .regionName(row.getRegionName())
                        .pct60Plus(row.getPct60Plus())
                        .bedsPer1000Elderly(row.getBedsPer1000Elderly())
                        .pressureIndex(row.getPressureIndex())
                        .build())
                .toList();
    }

    @Override
    public UrbanRuralDTO getUrbanRural() {
        // 全国口径：2010 五类 + 2020 城镇/乡村
        List<FactUrbanRuralAging> nationalRows = urbanRuralAgingMapper.selectList(
                new LambdaQueryWrapper<FactUrbanRuralAging>()
                        .eq(FactUrbanRuralAging::getRegionAdcode, NATIONAL_ADCODE)
                        .orderByAsc(FactUrbanRuralAging::getYear));
        // 分省明细：2010 六普（31 省 × 城乡四类）
        List<FactUrbanRuralAging> provinceRows = urbanRuralAgingMapper.selectList(
                new LambdaQueryWrapper<FactUrbanRuralAging>()
                        .ne(FactUrbanRuralAging::getRegionAdcode, NATIONAL_ADCODE)
                        .orderByAsc(FactUrbanRuralAging::getRegionAdcode));

        return UrbanRuralDTO.builder()
                .national(toUrbanRuralRows(nationalRows))
                .provinces(toUrbanRuralRows(provinceRows))
                .build();
    }

    @Override
    public List<PressureRankDTO> getPressureRank(Integer year, Integer limit) {
        int size = clampLimit(limit);
        List<FactAgingPressure> rows = agingPressureMapper.selectList(
                new LambdaQueryWrapper<FactAgingPressure>()
                        .eq(FactAgingPressure::getYear, year)
                        .orderByDesc(FactAgingPressure::getPressureIndex)
                        .last("LIMIT " + size));
        List<PressureRankDTO> result = new ArrayList<>(rows.size());
        for (int i = 0; i < rows.size(); i++) {
            FactAgingPressure row = rows.get(i);
            result.add(PressureRankDTO.builder()
                    .rank(i + 1)
                    .adcode(row.getRegionAdcode())
                    .regionName(row.getRegionName())
                    .pressureIndex(row.getPressureIndex())
                    .pct60Plus(row.getPct60Plus())
                    .depOld(row.getDepOld())
                    .bedsPer1000Elderly(row.getBedsPer1000Elderly())
                    .build());
        }
        return result;
    }

    /** limit 夹取到 1..31，防止非法入参 */
    private int clampLimit(Integer limit) {
        if (limit == null) {
            return 10;
        }
        return Math.max(1, Math.min(limit, MAX_LIMIT));
    }

    /** 城乡对比行转换 */
    private List<UrbanRuralRowDTO> toUrbanRuralRows(List<FactUrbanRuralAging> rows) {
        return rows.stream()
                .map(row -> UrbanRuralRowDTO.builder()
                        .adcode(row.getRegionAdcode())
                        .regionName(row.getRegionName())
                        .year(row.getYear())
                        .urbanRural(row.getUrbanRural())
                        .totalPop(row.getTotalPop())
                        .pop60Plus(row.getPop60Plus())
                        .pop65Plus(row.getPop65Plus())
                        .pct60Plus(row.getPct60Plus())
                        .pct65Plus(row.getPct65Plus())
                        .build())
                .toList();
    }
}