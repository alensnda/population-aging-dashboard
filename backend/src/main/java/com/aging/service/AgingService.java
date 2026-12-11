package com.aging.service;

import com.aging.dto.MapDTO;
import com.aging.dto.PressureRankDTO;
import com.aging.dto.PyramidDTO;
import com.aging.dto.RankDTO;
import com.aging.dto.SupplyDemandDTO;
import com.aging.dto.TrendDTO;
import com.aging.dto.UrbanRuralDTO;

import java.util.List;

/**
 * 老龄化图表数据服务（趋势 / 排行 / 金字塔 / 地图 / 供需 / 城乡 / 压力）
 */
public interface AgingService {

    /**
     * 全国老龄化趋势序列（2008—2025，抚养比为 null 时前端断点留空）
     */
    List<TrendDTO> getTrend();

    /**
     * 分省老龄化排行（按 60+ 占比排序，limit 夹取 1..31）
     */
    List<RankDTO> getProvinceRank(Integer year, String order, Integer limit);

    /**
     * 人口金字塔（分年龄×性别，region=0 为全国；2020 无省级单岁数据）
     */
    PyramidDTO getPyramid(Long region, Integer year);

    /**
     * 分省地图数据（排除全国行）
     */
    List<MapDTO> getProvinceMap(Integer year);

    /**
     * 养老供需散点（老龄化率 × 每千名老人床位数 × 压力指数；仅 2020 有数据）
     */
    List<SupplyDemandDTO> getSupplyDemand(Integer year);

    /**
     * 城乡老龄化对比（全国 2010↔2020 + 2010 分省明细）
     */
    UrbanRuralDTO getUrbanRural();

    /**
     * 养老压力指数排行（按 pressure_index 降序，rank 从 1 开始）
     */
    List<PressureRankDTO> getPressureRank(Integer year, Integer limit);
}